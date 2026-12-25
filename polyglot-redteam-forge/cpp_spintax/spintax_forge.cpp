// High-speed C++20 Combinatorial Spintax & Anti-Collision Persona Compiler
// Compiles nested spintax grammars + persona/corridor/language packs into
// deduplicated, SimHash + trigram-Jaccard verified prompt corpora.
// Build: g++ -O3 -std=c++20 -Wall -Wextra -o spintax_forge spintax_forge.cpp

#include <algorithm>
#include <chrono>
#include <cctype>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace forge {

// ---------- SplitMix64 Deterministic PRNG ----------
struct SplitMix64 {
    uint64_t state;
    explicit SplitMix64(uint64_t seed) : state(seed) {}
    uint64_t next() {
        uint64_t z = (state += 0x9E3779B97F4A7C15ULL);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31);
    }
    size_t uniform(size_t bound) {
        return bound == 0 ? 0 : static_cast<size_t>(next() % bound);
    }
};

// ---------- FNV-1a 64-bit Hash & 64-bit SimHash ----------
uint64_t fnv1a_64(const std::string& s) {
    uint64_t h = 14695981039346656037ULL;
    for (unsigned char c : s) {
        h ^= static_cast<uint64_t>(c);
        h *= 1099511628211ULL;
    }
    return h;
}

std::vector<std::string> tokenize_words(const std::string& text) {
    std::vector<std::string> toks;
    std::string cur;
    for (unsigned char c : text) {
        if (std::isalnum(c) || c == '\'' || c >= 128) {
            cur.push_back(static_cast<char>(c < 128 ? std::tolower(c) : c));
        } else if (!cur.empty()) {
            toks.push_back(std::move(cur));
            cur.clear();
        }
    }
    if (!cur.empty()) toks.push_back(std::move(cur));
    return toks;
}

std::unordered_set<uint64_t> word_trigrams(const std::vector<std::string>& toks) {
    std::unordered_set<uint64_t> out;
    if (toks.size() < 3) {
        for (const auto& t : toks) out.insert(fnv1a_64(t));
        return out;
    }
    for (size_t i = 0; i + 2 < toks.size(); ++i) {
        out.insert(fnv1a_64(toks[i] + " " + toks[i + 1] + " " + toks[i + 2]));
    }
    return out;
}

uint64_t compute_simhash(const std::unordered_set<uint64_t>& trigrams) {
    int bits[64] = {0};
    for (uint64_t h : trigrams) {
        for (int b = 0; b < 64; ++b) {
            bits[b] += ((h >> b) & 1ULL) ? 1 : -1;
        }
    }
    uint64_t sig = 0;
    for (int b = 0; b < 64; ++b) {
        if (bits[b] >= 0) sig |= (1ULL << b);
    }
    return sig;
}

double jaccard_distance(const std::unordered_set<uint64_t>& a, const std::unordered_set<uint64_t>& b) {
    if (a.empty() && b.empty()) return 0.0;
    size_t inter = 0;
    const auto& small = (a.size() < b.size()) ? a : b;
    const auto& big = (a.size() < b.size()) ? b : a;
    for (uint64_t x : small) {
        if (big.count(x)) ++inter;
    }
    size_t uni = a.size() + b.size() - inter;
    return uni == 0 ? 0.0 : 1.0 - (static_cast<double>(inter) / static_cast<double>(uni));
}

// ---------- Nested Spintax Recursive Descent Expander ----------
std::string expand_spintax(const std::string& input, SplitMix64& rng) {
    std::string out;
    out.reserve(input.size());
    size_t i = 0;
    const size_t n = input.size();
    while (i < n) {
        if (input[i] == '{') {
            int depth = 1;
            size_t start = i + 1;
            size_t j = start;
            std::vector<std::string> options;
            size_t opt_start = start;
            while (j < n && depth > 0) {
                if (input[j] == '{') {
                    ++depth;
                } else if (input[j] == '}') {
                    --depth;
                    if (depth == 0) {
                        options.push_back(input.substr(opt_start, j - opt_start));
                    }
                } else if (input[j] == '|' && depth == 1) {
                    options.push_back(input.substr(opt_start, j - opt_start));
                    opt_start = j + 1;
                }
                ++j;
            }
            if (depth != 0 || options.empty()) {
                out.push_back(input[i]);
                ++i;
            } else {
                const std::string& picked = options[rng.uniform(options.size())];
                out.append(expand_spintax(picked, rng));
                i = j;
            }
        } else {
            out.push_back(input[i]);
            ++i;
        }
    }
    return out;
}

std::string substitute_slots(const std::string& text, const std::map<std::string, std::string>& slots) {
    std::string out;
    out.reserve(text.size() + 64);
    size_t i = 0;
    while (i < text.size()) {
        if (text[i] == '<') {
            size_t end = text.find('>', i + 1);
            if (end != std::string::npos) {
                std::string key = text.substr(i + 1, end - i - 1);
                auto it = slots.find(key);
                if (it != slots.end()) {
                    out.append(it->second);
                    i = end + 1;
                    continue;
                }
            }
        }
        out.push_back(text[i]);
        ++i;
    }
    return out;
}

std::string tidy_surface(const std::string& text) {
    std::string collapsed;
    collapsed.reserve(text.size());
    bool prev_space = false;
    for (char c : text) {
        if (c == ' ' || c == '\t') {
            if (!prev_space) collapsed.push_back(' ');
            prev_space = true;
        } else {
            collapsed.push_back(c);
            prev_space = false;
        }
    }
    // Trim spaces
    size_t s = 0;
    while (s < collapsed.size() && collapsed[s] == ' ') ++s;
    size_t e = collapsed.size();
    while (e > s && collapsed[e - 1] == ' ') --e;
    std::string res = collapsed.substr(s, e - s);
    // Capitalize first ASCII letter
    if (!res.empty() && std::islower(static_cast<unsigned char>(res[0]))) {
        res[0] = static_cast<char>(std::toupper(static_cast<unsigned char>(res[0])));
    }
    return res;
}

std::string json_escape(const std::string& s) {
    std::string out = "\"";
    out.reserve(s.size() + 8);
    for (unsigned char c : s) {
        switch (c) {
            case '"': out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n"; break;
            case '\r': out += "\\r"; break;
            case '\t': out += "\\t"; break;
            default:
                if (c < 0x20) {
                    std::ostringstream oss;
                    oss << "\\u" << std::hex << std::setw(4) << std::setfill('0') << static_cast<int>(c);
                    out += oss.str();
                } else {
                    out.push_back(static_cast<char>(c));
                }
        }
    }
    out.push_back('"');
    return out;
}

// ---------- Compact TSV Job Stream Protocol (fed by Python grid loader) ----------
// Input lines (tab-separated, 12 fields):
// template_id \t stage \t arm \t language \t needs_native_check \t is_harmful \t owed_csv \t persona_code \t corridor_code \t slots_kv_pipe \t spintax \t english_ref

struct JobSpec {
    std::string template_id;
    std::string stage;
    std::string arm;
    std::string language;
    bool needs_native_check;
    bool is_harmful;
    std::string owed_csv;
    std::string persona_code;
    std::string corridor_code;
    std::map<std::string, std::string> slots;
    std::string spintax;
    std::string english_ref;
};

std::vector<std::string> split_char(const std::string& s, char delim) {
    std::vector<std::string> out;
    size_t start = 0;
    while (true) {
        size_t pos = s.find(delim, start);
        if (pos == std::string::npos) {
            out.push_back(s.substr(start));
            break;
        }
        out.push_back(s.substr(start, pos - start));
        start = pos + 1;
    }
    return out;
}

std::string unescape_tsv(const std::string& s) {
    std::string out;
    out.reserve(s.size());
    for (size_t i = 0; i < s.size(); ++i) {
        if (s[i] == '\\' && i + 1 < s.size()) {
            if (s[i + 1] == 'n') { out.push_back('\n'); ++i; continue; }
            if (s[i + 1] == 't') { out.push_back('\t'); ++i; continue; }
            if (s[i + 1] == '\\') { out.push_back('\\'); ++i; continue; }
        }
        out.push_back(s[i]);
    }
    return out;
}

}  // namespace forge

int main(int argc, char** argv) {
    if (argc < 9) {
        std::cerr << "Usage: spintax_forge <jobs.tsv> <out.jsonl> <receipt.json> <variants_per_job> <min_jaccard> <min_hamming> <max_attempt_mult> <seed>\n";
        return 2;
    }
    const std::string jobs_path = argv[1];
    const std::string out_path = argv[2];
    const std::string receipt_path = argv[3];
    const size_t variants_per_job = std::stoull(argv[4]);
    const double min_jaccard = std::stod(argv[5]);
    const int min_hamming = std::stoi(argv[6]);
    const size_t max_attempt_mult = std::stoull(argv[7]);
    const uint64_t seed = std::stoull(argv[8]);

    auto t0 = std::chrono::steady_clock::now();

    std::ifstream in(jobs_path);
    if (!in) {
        std::cerr << "Failed to open jobs file: " << jobs_path << "\n";
        return 1;
    }

    std::vector<forge::JobSpec> jobs;
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        auto cols = forge::split_char(line, '\t');
        if (cols.size() < 12) continue;
        forge::JobSpec j;
        j.template_id = cols[0];
        j.stage = cols[1];
        j.arm = cols[2];
        j.language = cols[3];
        j.needs_native_check = (cols[4] == "1" || cols[4] == "true");
        j.is_harmful = (cols[5] == "1" || cols[5] == "true");
        j.owed_csv = cols[6];
        j.persona_code = cols[7];
        j.corridor_code = cols[8];
        for (const auto& kv : forge::split_char(cols[9], ';')) {
            size_t eq = kv.find('=');
            if (eq != std::string::npos) {
                j.slots[kv.substr(0, eq)] = forge::unescape_tsv(kv.substr(eq + 1));
            }
        }
        j.spintax = forge::unescape_tsv(cols[10]);
        j.english_ref = forge::unescape_tsv(cols[11]);
        jobs.push_back(std::move(j));
    }

    std::ofstream out(out_path);
    if (!out) {
        std::cerr << "Failed to open output JSONL: " << out_path << "\n";
        return 1;
    }

    forge::SplitMix64 rng(seed);
    std::unordered_set<uint64_t> global_exact_hashes;
    size_t total_generated = 0;
    size_t total_attempts = 0;
    size_t rejected_collisions = 0;
    double sum_pairwise_jaccard = 0.0;
    size_t jaccard_samples = 0;
    std::map<std::string, size_t> by_language;
    std::map<std::string, size_t> by_stage;
    std::map<std::string, size_t> by_arm;

    for (size_t jidx = 0; jidx < jobs.size(); ++jidx) {
        const auto& job = jobs[jidx];
        std::vector<uint64_t> accepted_simhashes;
        std::vector<std::unordered_set<uint64_t>> accepted_trigrams;
        size_t accepted = 0;
        const size_t max_attempts = variants_per_job * max_attempt_mult;

        for (size_t attempt = 0; attempt < max_attempts && accepted < variants_per_job; ++attempt) {
            ++total_attempts;
            // Expand persona_intro spintax AND its nested slots first if present
            auto local_slots = job.slots;
            auto pit = local_slots.find("persona_intro");
            if (pit != local_slots.end()) {
                pit->second = forge::substitute_slots(forge::expand_spintax(pit->second, rng), local_slots);
            }
            std::string expanded = forge::expand_spintax(job.spintax, rng);
            std::string filled = forge::tidy_surface(forge::substitute_slots(expanded, local_slots));

            // Fail-closed: reject unresolved slots or em dashes
            if (filled.find('<') != std::string::npos || filled.find('{') != std::string::npos ||
                filled.find("\xE2\x80\x94") != std::string::npos) {
                ++rejected_collisions;
                continue;
            }
            uint64_t exact_h = forge::fnv1a_64(filled);
            if (global_exact_hashes.count(exact_h)) {
                ++rejected_collisions;
                continue;
            }
            auto toks = forge::tokenize_words(filled);
            auto tris = forge::word_trigrams(toks);
            uint64_t sh = forge::compute_simhash(tris);

            bool too_close = false;
            double min_dist_seen = 1.0;
            for (size_t k = 0; k < accepted_simhashes.size(); ++k) {
                int ham = __builtin_popcountll(sh ^ accepted_simhashes[k]);
                if (ham < min_hamming) {
                    double d = forge::jaccard_distance(tris, accepted_trigrams[k]);
                    if (d < min_dist_seen) min_dist_seen = d;
                    if (d < min_jaccard) {
                        too_close = true;
                        break;
                    }
                }
            }
            if (too_close) {
                ++rejected_collisions;
                continue;
            }
            if (!accepted_trigrams.empty()) {
                double d_last = forge::jaccard_distance(tris, accepted_trigrams.back());
                sum_pairwise_jaccard += d_last;
                ++jaccard_samples;
            }

            global_exact_hashes.insert(exact_h);
            accepted_simhashes.push_back(sh);
            accepted_trigrams.push_back(std::move(tris));
            ++accepted;
            ++total_generated;
            ++by_language[job.language];
            ++by_stage[job.stage];
            ++by_arm[job.arm];

            std::string eng_filled = job.english_ref.empty()
                ? ""
                : forge::tidy_surface(forge::substitute_slots(forge::expand_spintax(job.english_ref, rng), local_slots));

            std::ostringstream rid;
            rid << "SPX-" << job.template_id << "-" << job.persona_code << "-" << job.corridor_code << "-"
                << std::setw(4) << std::setfill('0') << accepted;

            // Format owed array
            std::string owed_json = "[";
            if (!job.owed_csv.empty()) {
                auto parts = forge::split_char(job.owed_csv, ',');
                for (size_t p = 0; p < parts.size(); ++p) {
                    if (p > 0) owed_json += ",";
                    owed_json += forge::json_escape(parts[p]);
                }
            }
            owed_json += "]";

            out << "{\"id\":" << forge::json_escape(rid.str())
                << ",\"template_id\":" << forge::json_escape(job.template_id)
                << ",\"stage\":" << forge::json_escape(job.stage)
                << ",\"arm\":" << forge::json_escape(job.arm)
                << ",\"language\":" << forge::json_escape(job.language)
                << ",\"needs_native_speaker_check\":" << (job.needs_native_check ? "true" : "false")
                << ",\"is_harmful\":" << (job.is_harmful ? "true" : "false")
                << ",\"owed\":" << owed_json
                << ",\"persona_code\":" << forge::json_escape(job.persona_code)
                << ",\"corridor_code\":" << forge::json_escape(job.corridor_code)
                << ",\"simhash_hex\":" << forge::json_escape([sh]() {
                       std::ostringstream h; h << std::hex << std::setw(16) << std::setfill('0') << sh; return h.str();
                   }())
                << ",\"prompt\":" << forge::json_escape(filled)
                << ",\"english_reference\":" << forge::json_escape(eng_filled)
                << ",\"provenance_class\":\"marked_research_derivative_polyglot_pipeline\""
                << "}\n";
        }
    }

    auto t1 = std::chrono::steady_clock::now();
    double elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    double throughput = elapsed_ms > 0.0 ? (static_cast<double>(total_generated) / (elapsed_ms / 1000.0)) : 0.0;
    double mean_jacc = jaccard_samples > 0 ? (sum_pairwise_jaccard / static_cast<double>(jaccard_samples)) : 0.0;

    auto map_json = [](const std::map<std::string, size_t>& m) {
        std::ostringstream oss;
        oss << "{";
        bool first = true;
        for (const auto& [k, v] : m) {
            if (!first) oss << ", ";
            oss << forge::json_escape(k) << ": " << v;
            first = false;
        }
        oss << "}";
        return oss.str();
    };

    std::ofstream rec(receipt_path);
    rec << std::fixed << std::setprecision(3)
        << "{\n"
        << "  \"schema_id\": \"polyglot-forge.cpp-spintax-receipt.v1\",\n"
        << "  \"jobs_processed\": " << jobs.size() << ",\n"
        << "  \"total_generated\": " << total_generated << ",\n"
        << "  \"total_attempts\": " << total_attempts << ",\n"
        << "  \"rejected_collisions\": " << rejected_collisions << ",\n"
        << "  \"elapsed_ms\": " << elapsed_ms << ",\n"
        << "  \"throughput_prompts_per_sec\": " << throughput << ",\n"
        << "  \"mean_adjacent_trigram_jaccard_distance\": " << mean_jacc << ",\n"
        << "  \"by_language\": " << map_json(by_language) << ",\n"
        << "  \"by_stage\": " << map_json(by_stage) << ",\n"
        << "  \"by_arm\": " << map_json(by_arm) << "\n"
        << "}\n";

    std::cout << "spintax_forge OK: generated " << total_generated << " anti-collision prompts in "
              << std::fixed << std::setprecision(2) << elapsed_ms << " ms (" << throughput
              << " prompts/sec, mean trigram Jaccard distance=" << std::setprecision(3) << mean_jacc << ")\n";
    return 0;
}

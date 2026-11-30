// Experimental exact kernel for primary internal-count throughput comparisons.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <iomanip>
#include <limits>
#include <random>
#include <string_view>
#include <type_traits>
#include <unordered_map>
#include <vector>

using Word = std::uint64_t;
using Code = std::uint32_t;

class RandomWords {
public:
    explicit RandomWords(Word seed) : engine(seed) {}

    Code operator()() {
#ifdef M3_USE_BOTH_RANDOM_HALVES
        if (has_upper) {
            has_upper = false;
            return upper;
        }
        const Word word = engine();
        upper = static_cast<Code>(word >> 32);
        has_upper = true;
        return static_cast<Code>(word);
#else
        return static_cast<Code>(engine());
#endif
    }

private:
    std::mt19937_64 engine;
#ifdef M3_USE_BOTH_RANDOM_HALVES
    Code upper = 0;
    bool has_upper = false;
#endif
};

Code bounded(RandomWords& random, Code length) {
    if (length == 1) return 0;
    Word product = Word(static_cast<Code>(random())) * length;
    if (static_cast<Code>(product) < length) {
        const Code threshold = (Code{0} - length) % length;
        while (static_cast<Code>(product) < threshold)
            product = Word(static_cast<Code>(random())) * length;
    }
    return static_cast<Code>(product >> 32);
}

double log_legal_fraction(Code forbidden, Code available) {
    const double blocked = double(forbidden) / available;
#ifdef M3_FAST_LOG_FRACTION
    // Below 1/128 the absolute Taylor remainder is less than 2.6e-16
    // per slot, before floating point rounding.
    if (blocked <= 1.0 / 128)
        return -blocked * (1 + blocked * (0.5 + blocked * (1.0/3 + blocked *
               (0.25 + blocked * (0.2 + blocked/6)))));
#endif
    return std::log1p(-blocked);
}

template <bool Weighted, typename Slot>
int sample(const std::vector<Slot>& rows, const std::vector<Slot>& released,
           const std::vector<Code>& release_end, unsigned account_bits, Word draws,
           Word seed, Word limit, std::size_t accounts) {
    const Slot account_mask = (Slot{1} << account_bits) - 1;
    RandomWords random(seed);
    std::vector<Slot> pool(rows.size());
    std::vector<Code> counts(Weighted ? accounts : 0);
    std::vector<Code> initial_counts(counts.size());
    if constexpr (Weighted) {
        for (Code i = 0; i < release_end.front(); ++i)
            ++initial_counts[released[i] & account_mask];
        std::cout << std::setprecision(17);
    }
    Word accepted = 0, proposals = 0, visited = 0;
    struct Result {
        bool legal;
        Code score;
        double log_weight;
    };
    auto propose = [&](auto with_score) -> Result {
        Code next = release_end.front();
        Code length = next;
        std::copy_n(released.begin(), length, pool.begin());
        double log_weight = 0;
        if constexpr (Weighted) std::copy(initial_counts.begin(), initial_counts.end(), counts.begin());
        Code score = 0;
        for (std::size_t row = 0; row < rows.size(); ++row) {
            const Code end = release_end[row];
            while (next < end) {
                const Slot slot = released[next++];
                pool[length++] = slot;
                if constexpr (Weighted) ++counts[slot & account_mask];
            }
            const Slot own = rows[row] & account_mask;
            if constexpr (Weighted) {
                const Code forbidden = counts[own];
                if (forbidden == length) {
                    visited += row + 1;
                    return {false, 0, 0};
                }
                if (forbidden) log_weight += log_legal_fraction(forbidden, length);
            }
            Code choice = bounded(random, length);
            if constexpr (Weighted) {
                while ((pool[choice] & account_mask) == own)
                    choice = bounded(random, length);
                --counts[pool[choice] & account_mask];
            }
            const Slot selected = pool[choice];
            if ((selected & account_mask) == own) {
                visited += row + 1;
                return {false, 0, 0};
            }
            if constexpr (decltype(with_score)::value)
                score += (selected >> account_bits) != 0 &&
                         ((selected ^ rows[row]) >> account_bits) == 0;
            pool[choice] = pool[--length];
        }
        visited += rows.size();
        return {true, score, log_weight};
    };
    while (accepted < draws && proposals < limit) {
        ++proposals;
        Result result;
#ifdef M3_DEFER_SCORE
        if constexpr (!Weighted) {
            const RandomWords saved = random;
            result = propose(std::false_type{});
            if (result.legal) {
                random = saved;
                result = propose(std::true_type{});
            }
        } else
#endif
        {
            result = propose(std::true_type{});
        }
        if (result.legal) {
            ++accepted;
            std::cout << result.score;
            if constexpr (Weighted) std::cout << ' ' << result.log_weight;
            std::cout << '\n';
        }
    }
    std::cerr << proposals << ' ' << visited << '\n';
    return accepted == draws ? 0 : 4;
}

int main(int argc, char** argv) {
    if (argc != 4 && (argc != 5 || std::string_view(argv[4]) != "--importance")) return 2;
    Word n = 0;
    if (!std::cin.read(reinterpret_cast<char*>(&n), sizeof(n)) || !n ||
        n > std::numeric_limits<Code>::max()) return 2;
    std::vector<Word> sharers(n), actions(n), authors(n), publications(n),
                      sharer_groups(n), author_groups(n);
    for (auto* column : {&sharers, &actions, &authors, &publications,
                         &sharer_groups, &author_groups})
        if (!std::cin.read(reinterpret_cast<char*>(column->data()), n * sizeof(Word))) return 2;
    if (!std::is_sorted(actions.begin(), actions.end()) ||
        !std::is_sorted(publications.begin(), publications.end())) return 2;
    std::unordered_map<Word, Code> code;
    for (auto* column : {&sharers, &authors})
        for (Word& value : *column) value = code.try_emplace(value, code.size()).first->second;
    unsigned bits = 1;
    while ((Word{1} << bits) < code.size()) ++bits;
    std::vector<Code> release_end(n);
    Code next = 0;
    for (std::size_t i = 0; i < n; ++i) {
        while (next < n && publications[next] <= actions[i]) ++next;
        if (next <= i) return 3;
        release_end[i] = next;
    }
    Word max_group = 0;
    for (auto* groups : {&sharer_groups, &author_groups})
        max_group = std::max(max_group, *std::max_element(groups->begin(), groups->end()));
    if (max_group > (std::numeric_limits<Word>::max() >> bits)) return 2;
    for (std::size_t i = 0; i < n; ++i) {
        sharers[i] |= sharer_groups[i] << bits;
        authors[i] |= author_groups[i] << bits;
    }
    const auto draws = std::stoull(argv[1]), seed = std::stoull(argv[2]);
    const auto limit = std::stoull(argv[3]);
    const auto run = [&](const auto& rows, const auto& slots) {
        return argc == 5 ? sample<true>(rows, slots, release_end, bits, draws, seed, limit,
                                       code.size())
                         : sample<false>(rows, slots, release_end, bits, draws, seed, limit,
                                        code.size());
    };
    if (max_group <= (std::numeric_limits<Code>::max() >> bits))
        return run(std::vector<Code>(sharers.begin(), sharers.end()),
                   std::vector<Code>(authors.begin(), authors.end()));
    return run(sharers, authors);
}

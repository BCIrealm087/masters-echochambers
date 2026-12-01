// Pilot the uniform simple bipartite degree-sequence reference.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <numeric>
#include <queue>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using Index = std::uint32_t;
using Word = std::uint64_t;

Word key(Index sharer, Index original) {
    return (Word(sharer) << 32) | original;
}

std::vector<Index> greedy(const std::vector<Index>& rows, const std::vector<Index>& degrees,
                          Index sharers) {
    std::vector<Index> counts(sharers);
    for (auto s : rows) ++counts[s];
    std::vector<Index> order(sharers), offsets(sharers);
    std::iota(order.begin(), order.end(), 0);
    std::partial_sum(counts.begin(), counts.end()-1, offsets.begin()+1);
    std::stable_sort(order.begin(), order.end(),
                     [&](Index a, Index b) { return counts[a] > counts[b]; });
    std::priority_queue<std::pair<Index, Index>> remaining;
    for (Index post = 0; post < degrees.size(); ++post)
        if (degrees[post]) remaining.emplace(degrees[post], post);
    std::vector<Index> result(rows.size());
    std::vector<std::pair<Index, Index>> kept;
    for (const auto s : order) {
        kept.clear();
        for (Index slot = 0; slot < counts[s]; ++slot) {
            if (remaining.empty()) throw std::runtime_error("Infeasible degree sequence");
            auto [degree, post] = remaining.top();
            remaining.pop();
            result[offsets[s]+slot] = post;
            if (degree > 1) kept.emplace_back(degree-1, post);
        }
        for (auto pair : kept) remaining.push(pair);
    }
    if (!remaining.empty()) throw std::runtime_error("Incomplete greedy realization");
    return result;
}

struct Counters {
    std::vector<std::array<Index, 3>> viewers;
    std::array<Word, 3> totals{};

    explicit Counters(Index originals) : viewers(originals) {}

    void update(Index original, Index side, int delta) {
        if (!side) return;
        auto& counts = viewers[original];
        const bool before = counts[side] != 0;
        const bool shared = counts[1] && counts[2];
        if (delta > 0) ++counts[side];
        else --counts[side];
        totals[side] += counts[side] != 0;
        totals[side] -= before;
        totals[0] += counts[1] && counts[2];
        totals[0] -= shared;
    }
};

int main(int argc, char** argv) {
    const std::string mode = argc >= 5 ? argv[4] : "";
    const bool save_masks = argc == 6 && mode == "masks";
    if (argc != 4 && !(argc == 5 && mode == "bands") && !save_masks) return 2;
    std::ofstream masks;
    if (save_masks) {
        masks.open(argv[5], std::ios::binary);
        if (!masks) return 2;
    }
    const auto sweeps = std::stoull(argv[1]);
    const auto seed = std::stoull(argv[2]);
    const std::string start = argv[3];
    if (start != "observed" && start != "greedy") return 2;
    std::array<Word, 3> header;
    if (!std::cin.read(reinterpret_cast<char*>(header.data()), sizeof(header))) return 2;
    const auto [edges, sharers, originals] = header;
    if (!edges || !sharers || !originals || edges > UINT32_MAX ||
        sharers > UINT32_MAX || originals > UINT32_MAX) return 2;
    std::vector<Index> rows(edges), items(edges), sides(edges);
    for (auto* column : {&rows, &items, &sides})
        if (!std::cin.read(reinterpret_cast<char*>(column->data()), edges*sizeof(Index))) return 2;
    if (!std::is_sorted(rows.begin(), rows.end()) || rows.back() >= sharers ||
        *std::max_element(items.begin(), items.end()) >= originals ||
        *std::max_element(sides.begin(), sides.end()) > 2) return 2;
    for (Word i = 1; i < edges; ++i)
        if (rows[i] == rows[i-1] && sides[i] != sides[i-1]) return 2;
    std::vector<Index> degrees(originals, 0);
    for (auto item : items) ++degrees[item];
    if (start == "greedy") items = greedy(rows, degrees, sharers);

    std::unordered_set<Word> present;
    present.reserve(edges);
    Counters counts(originals);
    for (Word e = 0; e < edges; ++e) {
        if (!present.insert(key(rows[e], items[e])).second) return 3;
        counts.update(items[e], sides[e], 1);
    }

    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<Index> choose(0, static_cast<Index>(edges-1));
    std::uniform_int_distribution<int> lazy(0, 1);
    Word accepted = 0;
    std::vector<char> mask(save_masks ? originals : 0);
    for (Word sweep = 0; sweep <= sweeps; ++sweep) {
        if (sweep > 0) {
            for (Word step = 0; step < edges; ++step) {
                if (lazy(rng)) continue;
                const Index first = choose(rng), second = choose(rng);
                const Index a = rows[first], b = rows[second];
                const Index p = items[first], q = items[second];
                if (a == b || p == q || present.count(key(a, q)) || present.count(key(b, p)))
                    continue;
                auto left = present.extract(key(a, p));
                auto right = present.extract(key(b, q));
                left.value() = key(a, q);
                right.value() = key(b, p);
                present.insert(std::move(left));
                present.insert(std::move(right));
                if (sides[first] != sides[second]) {
                    counts.update(p, sides[first], -1);
                    counts.update(q, sides[second], -1);
                    counts.update(q, sides[first], 1);
                    counts.update(p, sides[second], 1);
                }
                std::swap(items[first], items[second]);
                ++accepted;
            }
        }
        std::cout << sweep << ' ' << accepted << ' ' << counts.totals[1] << ' '
                  << counts.totals[2] << ' ' << counts.totals[0];
        if (mode == "bands") {
            std::array<Word, 4> bands{};
            for (Index post = 0; post < originals; ++post) {
                if (!counts.viewers[post][1] || !counts.viewers[post][2]) continue;
                const auto degree = degrees[post];
                ++bands[(degree >= 2) + (degree >= 10) + (degree >= 100)];
            }
            for (auto count : bands) std::cout << ' ' << count;
        }
        if (save_masks) {
            for (Index post = 0; post < originals; ++post)
                mask[post] = (counts.viewers[post][1] != 0) + 2 * (counts.viewers[post][2] != 0);
            if (!masks.write(mask.data(), mask.size())) return 5;
        }
        std::cout << '\n' << std::flush;
    }
    if (save_masks) {
        masks.close();
        if (!masks) return 5;
    }
    Counters check(originals);
    std::vector<Index> final_degrees(originals);
    for (Word e = 0; e < edges; ++e) {
        if (!present.count(key(rows[e], items[e]))) return 4;
        ++final_degrees[items[e]];
        check.update(items[e], sides[e], 1);
    }
    if (degrees != final_degrees || check.viewers != counts.viewers || check.totals != counts.totals) return 4;
}

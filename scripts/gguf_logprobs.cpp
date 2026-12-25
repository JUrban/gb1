// Conditional likelihood of a supplied continuation, one pair of byte strings at a time.
// Build against llama.cpp b13710. Input is private and is never echoed.
#include "llama.h"
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int limit = 1024;
static void check(bool ok, const char *why) {
    if (!ok) throw std::runtime_error(why);
}

static std::vector<llama_token> tokenize(const llama_vocab *v, const std::string &text, bool prefix) {
    std::vector<llama_token> ids(limit);
    int n = llama_tokenize(v, text.data(), int(text.size()), ids.data(), limit, prefix, false);
    check(n >= 0, "Too many tokens");
    ids.resize(n);
    if (!prefix && ids.empty()) {
        auto eos = llama_vocab_eos(v);
        check(eos != LLAMA_TOKEN_NULL, "Cannot score empty continuation without EOS");
        ids.push_back(eos);
    }
    check(!ids.empty(), "Need a nonempty prefix");
    return ids;
}

static double logprob(const float *z, int size, llama_token target) {
    check(z && target >= 0 && target < size, "Missing logits");
    const double high = *std::max_element(z, z+size);
    double sum = 0;
    for (int j = 0; j < size; j++) sum += std::exp(z[j] - high);
    double x = z[target] - high - std::log(sum);
    check(std::isfinite(x) && x <= 0, "Nonfinite probability");
    return x;
}

int main(int argc, char **argv) try {
    check(argc == 4, "Usage: gguf-logprobs MODEL THREADS GPU_LAYERS");
    const int threads = std::stoi(argv[2]), layers = std::stoi(argv[3]);
    check(threads > 0 && threads <= 128 && layers >= 0, "Invalid runtime parameters");
    llama_backend_init();
    auto mp = llama_model_default_params();
    mp.n_gpu_layers = layers;
    mp.use_extra_bufts = false;
    using Model = std::unique_ptr<llama_model, decltype(&llama_model_free)>;
    Model model(llama_model_load_from_file(argv[1], mp), llama_model_free);
    check(model != nullptr, "Model load failed");
    auto cp = llama_context_default_params();
    cp.n_ctx = cp.n_batch = limit;
    cp.n_ubatch = 256;
    cp.n_threads = cp.n_threads_batch = threads;
    cp.offload_kqv = layers > 0;
    cp.op_offload = layers > 0;
    using Ctx = std::unique_ptr<llama_context, decltype(&llama_free)>;
    Ctx ctx(llama_init_from_model(model.get(), cp), llama_free);
    check(ctx != nullptr, "Context init failed");
    using Batch = std::unique_ptr<llama_batch_ext, decltype(&llama_batch_ext_free)>;
    Batch b(llama_batch_ext_init(ctx.get()), llama_batch_ext_free);
    check(b != nullptr, "Batch init failed");
    const auto *vocab = llama_model_get_vocab(model.get());
    const int size = llama_vocab_n_tokens(vocab);
    std::cout << std::setprecision(16) << "ready " << size << std::endl;
    int a, n;
    while (std::cin >> a >> n) {
        check(a > 0 && a <= 65536 && n >= 0 && n <= 65536 && std::cin.get() == '\n', "Invalid frame");
        std::string pre(a, ' '), tail(n, ' ');
        check(bool(std::cin.read(pre.data(), a).read(tail.data(), n)), "Truncated input");
        auto ids = tokenize(vocab, pre, true);
        auto target = tokenize(vocab, tail, false);
        const int offset = int(ids.size())-1;
        ids.insert(ids.end(), target.begin(), target.end()-1);
        check(ids.size() <= limit, "Context limit exceeded");
        llama_memory_clear(llama_get_memory(ctx.get()), true);
        llama_batch_ext_clear(b.get());
        for (llama_pos pos = 0; pos < int(ids.size()); ++pos) {
            int idx = llama_batch_ext_add_token(b.get(), 0, ids[pos]);
            check(idx == pos && llama_batch_ext_set_pos(b.get(), idx, &pos)
                  && llama_batch_ext_set_output_logits(b.get(), idx, pos >= offset), "Batch construction failed");
        }
        check(llama_process(ctx.get(), LLAMA_PROCESS_TYPE_DECODE, b.get()) == 0, "Decode failed");
        std::vector<double> lp;
        for (int i = 0; i < int(target.size()); ++i) {
            lp.push_back(logprob(llama_get_logits_ith(ctx.get(), offset+i), size, target[i]));
        }
        std::cout << offset+1 << ' ' << target.size();
        for (double x : lp) std::cout << ' ' << x;
        std::cout << std::endl;
    }
    check(std::cin.eof(), "Invalid header");
    b.reset();
    ctx.reset();
    model.reset();
    llama_backend_free();
    return 0;
} catch (const std::exception &e) {
    std::cerr << "gguf-logprobs: " << e.what() << std::endl;
    return 1;
}

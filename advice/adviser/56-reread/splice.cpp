// CTC probabilities of all (left + word + right) targets on one line.
// Each input string is an encoded, zero-padded row. Label zero is the blank.
#include <algorithm>
#include <cmath>
#include <vector>

namespace {
struct State {
    int last = -1;
    std::vector<double> label, blank;
    explicit State(int t) : label(t+1), blank(t+1) {}
};

struct Line {
    int T, V;
    std::vector<double> prob;
    Line(int t, int v, const double* lp) : T(t), V(v), prob(size_t(t)*v) {
        std::transform(lp,lp+prob.size(),prob.begin(),[](double x){return std::exp(x);});
    }
    void blank(State& s, bool backward) const {
        s.last = -1;
        s.blank[0] = 1;
        std::fill(s.label.begin(),s.label.end(),0.);
        for (int i=0;i<T;++i)
            s.blank[i+1] = s.blank[i]*prob[size_t(backward ? T-1-i : i)*V];
    }
    void extend(const State& prev, int ch, State& next, bool backward=false) const {
        next.last = ch;
        next.label[0] = next.blank[0] = 0;
        const double skip = prev.last==ch ? 0. : 1.;
        for (int i=0;i<T;++i) {
            const double* p = &prob[size_t(backward ? T-1-i : i)*V];
            next.label[i+1] = (next.label[i]+prev.blank[i]+skip*prev.label[i])*p[ch];
            next.blank[i+1] = (next.label[i]+next.blank[i])*p[0];
        }
    }
    void boundary(const int* text, int width, State& out, bool backward) const {
        blank(out,backward);
        State tmp(T);
        int n = 0;
        while (n<width && text[n]) ++n;
        for (int j=0;j<n;++j) {
            extend(out,text[backward ? n-1-j : j],tmp,backward);
            std::swap(out,tmp);
        }
    }
    double join(const State& word, const State& suffix) const {
        // A path has exactly one LAST frame of the final character in word.
        // Blank frames after that instant belong exclusively to the suffix.
        double total = 0;
        const double skip = word.last==suffix.last ? 0. : 1.;
        for (int i=1;i<=T;++i)
            total += word.label[i]*(suffix.blank[T-i]+skip*suffix.label[T-i]);
        return total;
    }
};

bool valid(const int* seq,int n,int width,int v,bool nonempty) {
    for (int i=0;i<n;++i) {
        bool end = false;
        for (int j=0;j<width;++j) {
            int c = seq[size_t(i)*width+j];
            if (c<0 || c>=v || (c && end) || (j==0 && nonempty && !c)) return false;
            end = !c;
        }
    }
    return true;
}
}

extern "C" int gb1_splice(int t,int v,const double* lp,int gaps,int width,const int* left,
                            const int* right,int count,int longest,const int* bank,double* result) {
    if (t<=0 || v<2 || gaps<=0 || width<=0 || count<=0 || longest<=0) return 1;
    if (!valid(left,gaps,width,v,false) || !valid(right,gaps,width,v,false)
        || !valid(bank,count,longest,v,true)) return 2;
    try {
        Line line(t,v,lp);
        std::vector<State> stack(longest+1,State(t));
        State suffix(t);
        for (int i=0;i<gaps;++i) {
            line.boundary(left+size_t(i)*width,width,stack[0],false);
            line.boundary(right+size_t(i)*width,width,suffix,true);
            for (int j=0;j<count;++j) {
                const int* chars = bank+size_t(j)*longest;
                int depth = 0;
                // Neighbouring dictionary words can reuse their common prefix.
                if (j) while (depth<longest && chars[depth] && chars[depth]==chars[depth-longest])
                    ++depth;
                for (;depth<longest && chars[depth];++depth)
                    line.extend(stack[depth],chars[depth],stack[depth+1]);
                result[size_t(i)*count+j] = line.join(stack[depth],suffix);
            }
        }
        return 0;
    } catch (...) {
        return 3;
    }
}

// C++ port of htr/decode.py (character scheme, sentence reset on); the language model stays in Python (callback, cached here).
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <string>
using namespace std; typedef double (*LMCB)(int,int,int);
static const double NEG=-1e30; static inline double lse(double a,double b){ if(a<b) swap(a,b); return b<=NEG/2? a : a+log1p(exp(b-a)); }
struct TN{ int ch[30]; int word; double best; };
struct St{ double lm; int a,b; int node; int len; bool oov; bool ok; };   // len==0: no unfinished word
struct Lex{ vector<TN> t; vector<char> gen; int N; unordered_map<uint64_t,double> cache; LMCB cb; double unk; bool ahead;
  int S() {return N+100;} int U(){return N+101;}
  double lp(int a,int b,int w){ uint64_t k=((uint64_t)a<<42)|((uint64_t)b<<21)|w; auto i=cache.find(k); if(i!=cache.end()) return i->second; double v=cb(a,b,w); cache[k]=v; return v; } };
extern "C" {
void* lex_new(int N,const uint8_t* s,const int* len,const char* gen,LMCB cb){ Lex*L=new Lex; L->N=N; L->cb=cb; L->gen.assign(gen,gen+N); L->ahead=false; TN z; memset(z.ch,-1,sizeof z.ch); z.word=-1; z.best=-1e9; L->t.push_back(z);
  for(int i=0;i<N;i++){ int n=0; for(int j=0;j<len[i];j++){ int c=*s++; if(L->t[n].ch[c]<0){ L->t.push_back(z); L->t[n].ch[c]=L->t.size()-1; } n=L->t[n].ch[c]; } L->t[n].word=i; } return L; }
void lex_ahead(void*p,const double*u,const uint8_t*s,const int*len,double unk){ Lex*L=(Lex*)p; for(int i=0;i<L->N;i++){ int n=0; for(int j=0;j<len[i];j++){ n=L->t[n].ch[*s++]; L->t[n].best=max(L->t[n].best,u[i]); } } L->unk=unk; L->ahead=true; }
struct Cfg{ double alpha,beta,obase,ochar,floor,genpen,bonus; int beam,maxc,look,sentmask_dummy; };
// symbols: 1 blank char, 2..30 letters, others punctuation; sent[c]=1 for . ! ? : ;
int decode(void*p,const Cfg*C,const float*lpm,int T,int V,const uint8_t*sent,int ca,int cb_,int maxout,int cap,uint8_t*txt,int*tlen,double*am,double*lm,int*ctx){
  Lex&L=*(Lex*)p; auto fin=[&](St s){ if(!s.len) return s; int w=s.oov?-1:L.t[s.node].word;
    if(w>=0){ s.lm+=C->alpha*L.lp(s.a,s.b,w); if(L.gen[w]) s.lm+=C->genpen; s.a=s.b; s.b=w; }
    else { if(!s.oov) s.lm+=C->obase+C->ochar*s.len; s.lm+=C->alpha*L.lp(s.a,s.b,L.U()); s.a=s.b; s.b=L.U(); }
    s.lm+=C->beta; s.node=0; s.len=0; s.oov=false; return s; };
  auto ext=[&](St s,int prev,int c){ if(c>=2&&c<=31){ s.len++; if(s.oov){ s.lm+=C->ochar; return s; } int n=L.t[s.node].ch[c-2]; if(n>=0){ s.node=n; return s; } s.lm+=C->obase+C->ochar*s.len; s.oov=true; return s; }
    if(c==1){ if(prev<=1){ s.ok=false; return s; } s=fin(s); if(sent[prev]) s.a=s.b=L.S(); return s; }
    s=fin(s); s.lm+=C->alpha*L.lp(s.a,s.b,L.N+c)+C->beta; s.a=s.b; s.b=L.N+c; return s; };
  auto ah=[&](const St&s){ if(!C->look||!s.ok||!s.len) return 0.0; return C->alpha*(s.oov?L.unk:L.t[s.node].best)+C->beta; };
  vector<int> par{-1},sym{0}; vector<St> info{{0,ca,cb_,0,0,false,true}}; vector<double> la{0}; unordered_map<uint64_t,int> child;
  struct B{int n; double pb,pnb;}; vector<B> beam{{0,0.0,NEG}}; vector<int> slot{-1};
  for(int t=0;t<T;t++){ const float*r=lpm+(size_t)t*V; vector<int> o; for(int c=1;c<V;c++) if(r[c]>C->floor) o.push_back(c); stable_sort(o.begin(),o.end(),[&](int x,int y){return r[x]>r[y];}); if((int)o.size()>C->maxc) o.resize(C->maxc);
    vector<B> nw; auto get=[&](int n)->B&{ if(slot[n]<0){ slot[n]=nw.size(); nw.push_back({n,NEG,NEG}); } return nw[slot[n]]; };
    for(auto&h:beam){ double tot=lse(h.pb,h.pnb); int last=sym[h.n]; { B&n=get(h.n); n.pb=lse(n.pb,tot+r[0]); if(h.n) n.pnb=lse(n.pnb,h.pnb+r[last]); }
      for(int c:o){ double q=(c==last?h.pb:tot)+r[c]; if(q<=NEG/2) continue; uint64_t k=((uint64_t)h.n<<8)|c; auto it=child.find(k); int nn;
        if(it==child.end()){ nn=par.size(); child[k]=nn; par.push_back(h.n); sym.push_back(c); info.push_back(ext(info[h.n],last,c)); la.push_back(ah(info.back())); slot.push_back(-1); } else nn=it->second;
        if(!info[nn].ok) continue; B&n=get(nn); n.pnb=lse(n.pnb,q); } }
    vector<pair<double,int>> sc; for(auto&b:nw){ sc.push_back({lse(b.pb,b.pnb)+info[b.n].lm+la[b.n],b.n}); }
    int K=min((int)sc.size(),C->beam); partial_sort(sc.begin(),sc.begin()+K,sc.end(),greater<pair<double,int>>());
    vector<B> nb; for(int i=0;i<K;i++) nb.push_back(nw[slot[sc[i].second]]); for(auto&b:nw) slot[b.n]=-1; beam.swap(nb); }
  vector<pair<double,int>> f; vector<St> fs; for(size_t i=0;i<beam.size();i++){ fs.push_back(fin(info[beam[i].n])); f.push_back({-(lse(beam[i].pb,beam[i].pnb)+fs[i].lm),(int)i}); }
  stable_sort(f.begin(),f.end(),[](auto&x,auto&y){return x.first<y.first;}); int n=0;
  for(auto&q:f){ if(n>=maxout) break; int i=q.second; vector<uint8_t> s; for(int k=beam[i].n;k>0;k=par[k]) s.push_back(sym[k]); reverse(s.begin(),s.end()); int l=min((int)s.size(),cap); memcpy(txt+(size_t)n*cap,s.data(),l); tlen[n]=l; am[n]=lse(beam[i].pb,beam[i].pnb); lm[n]=fs[i].lm;
    int a=fs[i].a,b=fs[i].b; if(b>L.N&&b<L.N+100&&sent[b-L.N]) a=b=L.S(); ctx[2*n]=a; ctx[2*n+1]=b; n++; }
  return n; } }
extern "C" double ctc(const float*lp,int T,int V,const int*y,int n){ int S=2*n+1; vector<double> a(S,NEG),b(S); vector<int> e(S,0); for(int i=0;i<n;i++) e[2*i+1]=y[i]; a[0]=lp[0]; if(S>1) a[1]=lp[e[1]];
  for(int t=1;t<T;t++){ const float*r=lp+(size_t)t*V; for(int s=0;s<S;s++){ double v=a[s]; if(s) v=lse(v,a[s-1]); if(s>1&&(s&1)&&e[s]!=e[s-2]) v=lse(v,a[s-2]); b[s]=v<=NEG/2?NEG:v+r[e[s]]; } a.swap(b); } return S>1?lse(a[S-1],a[S-2]):a[0]; }

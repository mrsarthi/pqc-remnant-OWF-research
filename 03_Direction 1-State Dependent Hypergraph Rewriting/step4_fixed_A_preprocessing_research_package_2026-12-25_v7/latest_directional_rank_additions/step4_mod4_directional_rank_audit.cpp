#include <bits/stdc++.h>
using namespace std;
using u64=uint64_t;
static mt19937_64 rng(202612261401ULL);

vector<vector<int>> null_basis(vector<vector<int>> A, int &rankA){
 int m=A.size(), k=A[0].size(); vector<int> piv; int r=0;
 for(int c=0;c<k;c++){
  int p=-1; for(int i=r;i<m;i++) if(A[i][c]){p=i;break;}
  if(p<0) continue; swap(A[p],A[r]);
  for(int i=0;i<m;i++) if(i!=r && A[i][c]) for(int j=c;j<k;j++) A[i][j]^=A[r][j];
  piv.push_back(c); r++; if(r==m) break;
 }
 vector<int> isp(k); for(int x:piv) isp[x]=1;
 vector<vector<int>> V(k);
 for(int f=0;f<k;f++) if(!isp[f]){
  vector<int> v(k); v[f]=1;
  for(int i=0;i<r;i++) if(A[i][f]) v[piv[i]]=1;
  for(int j=0;j<k;j++) if(v[j]) V[j].push_back((int)0); // unused
 }
 // Return as k x d matrix encoded rows as bit masks in caller.
 rankA=r; return V;
}

vector<u64> null_rows(vector<vector<int>> A,int &rankA){
 int m=A.size(),k=A[0].size(); vector<int> piv; int r=0;
 for(int c=0;c<k;c++){
  int p=-1;for(int i=r;i<m;i++)if(A[i][c]){p=i;break;}
  if(p<0)continue;swap(A[p],A[r]);
  for(int i=0;i<m;i++)if(i!=r&&A[i][c])for(int j=c;j<k;j++)A[i][j]^=A[r][j];
  piv.push_back(c);r++;if(r==m)break;
 }
 rankA=r;vector<int> isp(k);for(int x:piv)isp[x]=1;vector<u64> Vrow(k,0);int col=0;
 for(int f=0;f<k;f++)if(!isp[f]){
  Vrow[f]|=(1ULL<<col);
  for(int i=0;i<r;i++)if(A[i][f])Vrow[piv[i]]|=(1ULL<<col);
  col++;
 }
 return Vrow;
}

int rank_vecs(vector<u64> vecs,int n){
 u64 basis[64]={};int rr=0;
 for(u64 x:vecs){
  while(x){int p=63-__builtin_clzll(x);if(basis[p])x^=basis[p];else{basis[p]=x;rr++;break;}}
 }
 return rr;
}

vector<u64> forms_candidate(const vector<vector<int>>& A0,const vector<u64>& Vrow,int n){
 int k=2*n;vector<u64>P(n,0);
 // P_i[a,b] = sum_j A0[i,j] V[j,a]V[j,b], stored by row a bits b.
 for(int i=0;i<n;i++){
  vector<u64> rows(n,0);
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){
   int v=0;for(int j=0;j<k;j++)if(A0[i][j])v^=((Vrow[j]>>a)&1ULL)&((Vrow[j]>>b)&1ULL);
   if(v){rows[a]|=1ULL<<b;rows[b]|=1ULL<<a;}
  }
  // store rows contiguously by packing into vector? P supports n rows, need flatten n*n <= 400.
  // use one u64 per equation only if n<=64 but matrix n*n not fit; returned below via global pattern not used.
 }
 return P;
}

int main(){
 vector<pair<int,int>> cfg={{8,30},{10,20},{12,12},{14,8},{16,4},{18,2},{20,1}};
 ofstream out("/mnt/data/step4_mod4_directional_rank_audit_compiled.csv");
 ofstream sum("/mnt/data/step4_mod4_directional_rank_summary_compiled.csv");
 out<<"n,k,rep,system,min_directional_rank,mean_directional_rank,median_directional_rank,directions_total";
 for(int r=0;r<=20;r++)out<<",directions_rank_"<<r;out<<"\n";
 sum<<"n,k,matrices,candidate_mean_min,candidate_mean_directional,control_mean_min,control_mean_directional\n";
 for(auto [n,reps]:cfg){
  double cmin=0,cmean=0,rmin=0,rmean=0;
  for(int rep=0;rep<reps;rep++){
   int k=2*n,ra=0;vector<vector<int>> A0(n,vector<int>(k));
   for(auto &row:A0)for(int &x:row)x=(int)(rng()&1ULL);
   auto Vrow=null_rows(A0,ra);while(ra<n){for(auto &row:A0)for(int &x:row)x=(int)(rng()&1ULL);Vrow=null_rows(A0,ra);} 
   vector<vector<u64>> cand(n,vector<u64>(n,0)), ctrl(n,vector<u64>(n,0));
   for(int i=0;i<n;i++){
    for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){
     int v=0;for(int j=0;j<k;j++)if(A0[i][j])v^=(int)(((Vrow[j]>>a)&1ULL)&((Vrow[j]>>b)&1ULL));
     if(v){cand[i][a]|=1ULL<<b;cand[i][b]|=1ULL<<a;}
     if((rng()&1ULL)){ctrl[i][a]|=1ULL<<b;ctrl[i][b]|=1ULL<<a;}
    }
   }
   for(int system=0;system<2;system++){
    auto &forms=(system==0?cand:ctrl);u64 N=1ULL<<n;vector<u64> hist(n+1);double mean=0;int mn=n+1;vector<u64> cols(n);
    for(u64 v=1;v<N;v++){
     for(int i=0;i<n;i++){
      u64 z=0;for(int a=0;a<n;a++)if(__builtin_parityll(forms[i][a]&v))z|=1ULL<<a;
      cols[i]=z;
     }
     int rr=rank_vecs(cols,n);hist[rr]++;mean+=rr;mn=min(mn,rr);
    }
    mean/=double(N-1);vector<int> ranks;
    // median from cumulative histogram
    u64 half=(N-1+1)/2,acc=0;int med=0;for(;med<=n;med++){acc+=hist[med];if(acc>=half)break;}
    out<<n<<","<<k<<","<<rep<<","<<(system==0?"candidate":"random_mq_control")<<","<<mn<<","<<setprecision(12)<<mean<<","<<med<<","<<(N-1);
    for(int rr=0;rr<=20;rr++)out<<","<<(rr<=n?hist[rr]:0);out<<"\n";
    if(system==0){cmin+=mn;cmean+=mean;}else{rmin+=mn;rmean+=mean;}
   }
   cerr<<"done n="<<n<<" rep="<<rep<<"\n";
  }
  cmin/=reps;cmean/=reps;rmin/=reps;rmean/=reps;
  sum<<n<<","<<2*n<<","<<reps<<","<<cmin<<","<<cmean<<","<<rmin<<","<<rmean<<"\n";
  cerr<<"SUMMARY n="<<n<<" cand_min="<<cmin<<" ctrl_min="<<rmin<<"\n";
 }
}

// Enumerate prefixes (length k-2) of pairwise coprime prime powers x1<x2<... with
// sum 1/x_i < 1, for the equation sum_{i<=k} 1/x_i - 1/prod x_i = 1.
// For each prefix: remaining two (a<b) satisfy (d a - P)(d b - P) = P^2 - d, rem = d/P.
// Small a-range: solved directly -> "CAND" lines on stdout stream 2 (file cand).
// Large a-range: emit "N P d last seq..." for external factoring.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static int K; static u64 seq[32]; static FILE *fN,*fC; static u64 T=4000;
static unsigned long long nfac=0,ndir=0,nx=0;
static u64 mulmod(u64 a,u64 b,u64 m){return (u128)a*b%m;}
static u64 powmod(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=mulmod(r,a,m);a=mulmod(a,a,m);e>>=1;}return r;}
static int isprime(u64 n){
  if(n<2)return 0; static const u64 sp[]={2,3,5,7,11,13,17,19,23,29,31,37};
  for(int i=0;i<12;i++){if(n%sp[i]==0)return n==sp[i];}
  u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;}
  for(int i=0;i<12;i++){u64 x=powmod(sp[i],d,n);if(x==1||x==n-1)continue;int c=0;
    for(int r=1;r<s;r++){x=mulmod(x,x,n);if(x==n-1){c=1;break;}} if(!c)return 0;}
  return 1;}
static u64 ipow(u64 b,int e){u128 r=1;for(int i=0;i<e;i++){r*=b;if(r>(u128)UINT64_MAX)return 0;}return (u64)r;}
// returns 1 if prime, 2 if proper prime power, 0 otherwise
static int ispp(u64 x){
  if(isprime(x))return 1;
  for(int e=2;e<64&&((u64)1<<e)<=x;e++){
    u64 r=(u64)llround(pow((double)x,1.0/e));
    for(u64 c=(r>1?r-1:1);c<=r+1;c++) if(c>1&&ipow(c,e)==x&&isprime(c))return 2;
  }
  return 0;}
static u64 gcd64(u64 a,u64 b){while(b){u64 t=a%b;a=b;b=t;}return a;}
static void p128(FILE*f,u128 v){char b[50];int i=49;b[i]=0;if(!v)b[--i]='0';while(v){b[--i]='0'+(int)(v%10);v/=10;}fputs(b+i,f);}
static int REQ=0;
static void rec0(int n,u128 P,u128 d,int m,int has);
static void rec(int n,u128 P,u128 d,int m){rec0(n,P,d,m,0);}
static void rec0(int n,u128 P,u128 d,int m,int has){ // n chosen, m remaining
  u64 last=n?seq[n-1]:1;
  if(m==2){
    u128 lo=P/d+1; if(lo<=last)lo=last+1; u128 hi=(2*P-1)/d; // a*d<2P
    if(hi<lo)return;
    if(hi-lo<=T){ ndir++;
      for(u128 a=lo;a<=hi;a++){u128 u=d*a-P; u128 num=P*a-1; if(num%u==0){u128 b=num/u; if(b>a){
        fprintf(fC,"CAND");for(int i=0;i<n;i++)fprintf(fC," %llu",(unsigned long long)seq[i]);fputc(' ',fC);p128(fC,a);fputc(' ',fC);p128(fC,b);fputc('\n',fC);}}}
    } else { nfac++;
      if(fN){p128(fN,P*P-d);fputc(' ',fN);p128(fN,P);fputc(' ',fN);p128(fN,d);for(int i=0;i<n;i++)fprintf(fN," %llu",(unsigned long long)seq[i]);fputc('\n',fN);}
    }
    return;
  }
  u128 lo=P/d+1; if(lo<=last)lo=last+1; u128 hi=((u128)m*P-1)/d;
  if(hi>(u128)1<<62){fprintf(stderr,"RANGE TOO BIG at depth %d\n",n);exit(1);}
  for(u64 x=(u64)lo;x<=(u64)hi;x++){
    if(gcd64(x,(u64)(P%x))!=1)continue;
    int t=ispp(x); if(!t)continue;
    if(REQ&&!has&&t!=2&&n+1>=REQ)continue;
    nx++; seq[n]=x; rec0(n+1,P*x,d*x-P,m-1,has||t==2);
  }
}
static void usage(void){fprintf(stderr,
"usage: giuga_enum K [T [NFILE [CANDFILE]]]\n"
"  K         number of terms (prime-power components), e.g. 8\n"
"  T         a-ranges up to this length are solved directly (default 4000)\n"
"  NFILE     output: one line \"N P d x1 x2 ...\" per prefix that needs N = P^2-d factored\n"
"            (use - to only count)\n"
"  CANDFILE  output: integer solutions found directly (default: stdout)\n"
"environment:\n"
"  REQ=r     only prefixes with a proper prime power among the r smallest terms\n"
"example:  ./giuga_enum 8 4000 N8 cand8\n");}
int main(int c,char**v){if(c<2||atoi(v[1])<3){usage();return 2;}
  if(getenv("REQ"))REQ=atoi(getenv("REQ"));K=atoi(v[1]); if(c>2)T=strtoull(v[2],0,10);
  // optional fixed first elements: v[5..]
  fN=(c>3&&v[3][0]!='-')?fopen(v[3],"w"):NULL; fC=(c>4)?fopen(v[4],"w"):stdout;
  int n=0;u128 P=1,d=1;
  for(int i=5;i<c;i++){u64 x=strtoull(v[i],0,10);seq[n++]=x;d=d*x-P;P*=x;}
  rec(n,P,d,K-n);
  fprintf(stderr,"k=%d nodes=%llu direct=%llu tofactor=%llu\n",K,nx,ndir,nfac);return 0;}

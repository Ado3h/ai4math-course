using System;
using System.Threading.Tasks;
using System.Linq;
public class Cover {
 const int P=863;
 static int[][] blocks;
 int[] pts=new int[60],d=new int[432],hist=new int[60];
 long total,open; int high;
 int c;
 long checks;
 int depth;
 // Try all choices of an omitted point in increasing index order.
 // Points before start (except removed points) are mandatory.
 void Reduce(int m,int start,int level){
    checks++; depth=Math.Max(depth,level);
    if(Bound()<7146-32*c-84)return;
    if(m==28){open++;return;}
    for(int j=start;j<=28;j++){
        int x=pts[j];
        for(int i=j;i<m-1;i++)pts[i]=pts[i+1];
        pts[m-1]=x;
        Pop(m-1);
        Reduce(m-1,j,level+1);
        Add(x,m-1);
        for(int i=m-1;i>j;i--)pts[i]=pts[i-1];
        pts[j]=x;
    }
 }

 long[] seen=new long[10],cut=new long[10];
 int Future(int s){
 int rem=378,score=0, budget=s*(55-s)/2;
 for(int k=c;k>=0;k--){
 int cnt=k==0?431-hist[1]:hist[k]-(k==c?0:hist[k+1]);
 if(cnt==0)continue;
 int inc=Math.Min(2*s,c-k);
 if(inc>0 && budget>0){
 int num=Math.Min(cnt,budget/inc);
 int take=Math.Min(rem,(k+inc)*num);
 score+=take*(k+inc);rem-=take;
 if(rem==0)return score;
 cnt-=num;budget-=num*inc;
 if(cnt>0 && budget>0){
 int a=Math.Min(rem,k+budget);score+=a*(k+budget);rem-=a;cnt--;budget=0;
 if(rem==0)return score;
 }}
 int part=Math.Min(rem,cnt*k);
 score+=part*k;rem-=part;
 if(rem==0)return score;
 }
 return score;
 }
 void Add(int i,int m){
 for(int j=0;j<m;j++){
 int t=Math.Abs(i-pts[j]);if(t>431)t=P-t;
 int k=++d[t];hist[k]++;
 }pts[m]=i;
 }
 void Pop(int m){
 int i=pts[m];for(int j=0;j<m;j++){
 int t=Math.Abs(i-pts[j]);if(t>431)t=P-t;
 hist[d[t]--]--;
 }}
 int Bound(){
 int rem=378,score=0;
 for(int k=c;k>0;k--){
 int take=Math.Min(rem,k*(hist[k]-(k==c?0:hist[k+1])));
 score+=take*k;rem-=take;
 if(rem==0)return score;
 }return score;
 }
 void Visit(int first,int m,int left){
 if(left==0){
 total++;int b=Bound();high=Math.Max(high,b);
 if(b>=7146-32*c-84)Reduce(m,0,0);
 return;
 }
 for(int i=first;i<=blocks.Length-left;i++){
 int n=m;
 if(m+blocks[i].Length*left<28)break;
 int size=blocks[i].Length;
 if(m>=12 && (i==first || size!=blocks[i-1].Length)){
 seen[left]++;
 int b=Future(Math.Min(28,size*left));
 if(b<7146-32*c-84){cut[left]++;break;}
 }
 foreach(int x in blocks[i])Add(x,n++);
 Visit(i+1,n,left-1);
 while(n>m)Pop(--n);
 }}
 public static void Go(int r){
 if(r<4 || r>9)throw new ArgumentOutOfRangeException();
 bool[] q=new bool[P+1];q[P]=true;for(int i=0;i<P;i++)q[i*i%P]=true;
 blocks=Enumerable.Range(1,P-1).Where(i=>!q[i]&&q[i-1]).Select(i=>Enumerable.Range(i,P-i).TakeWhile(x=>!q[x]).ToArray()).OrderByDescending(a=>a.Length).ToArray();
 long[] sums=new long[10];long checks=0;int depth=0;long total=0,open=0;int high=0;object gate=new object();
 Parallel.For(0,blocks.Length,new ParallelOptions{MaxDegreeOfParallelism=8},i=>{
 var z=new Cover();z.c=28-r;
 int m=0;foreach(int x in blocks[i])z.Add(x,m++);
 z.Visit(i+1,m,r-1);lock(gate){for(int k=0;k<10;k++)sums[k]+=z.seen[k];checks+=z.checks;depth=Math.Max(depth,z.depth);total+=z.total;open+=z.open;high=Math.Max(high,z.high);}
 });
 Console.WriteLine("checks {0} depth {1}",checks,depth);Console.WriteLine("r={0} total={1} open={2} high={3}",r,total,open,high);
 }
}


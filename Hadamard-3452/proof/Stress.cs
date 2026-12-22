using System;
using System.Linq;
using System.Collections.Generic;
using System.Threading.Tasks;
public class Stress {
 static int[][] blocks;
 static long[,] choose=new long[217,10];
 int[] a=new int[64],h=new int[432],freq=new int[64];
 int c,goal;
 long count,nodes,refined;
 // Upper bounds on sums of j largest multiplicities. Compare squares
 // of differences of the concave prefix envelope.
 int Upper(int s){
   int k=0,prefix=0,last=0,score=0;
   int extra=378-(28-s)*(27-s)/2;
   for(int v=c;v>=0;v--){
     int times=v==0?431-k:freq[v];
     while(times-->0){
       k++;prefix+=v;
       int val=Math.Min(378,Math.Min(k*c,prefix+Math.Min(2*s*k,extra)));
       if(k<28)val=Math.Min(val,k*(55-k)/2);
       int delta=val-last;
       score+=delta*delta;last=val;
       if(delta<0)throw new Exception("negative"); if(last==378)return score;
       if(score+delta*(378-last)<goal)return 0;
     }
   }
   return 0;
 }
 // Direct top-cap test after removal, independent of incremental histogram
 void Verify(int[] set,int fixedCount){
   refined++;
   int[] b=new int[432];
   foreach(int x in set)foreach(int y in set)if(y<x){
     int t=x-y;if(t>431)t=863-t;
     b[t]++;
   }
   Array.Sort(b);int rem=378,energy=0;
   for(int i=b.Length-1;rem>0;i--){
     int z=Math.Min(rem,Math.Min(b[i],c));energy+=z*z;rem-=z;
   }
   if(energy<goal)return;
   if(set.Length==28)throw new Exception("unresolved");
   for(int i=fixedCount;i<=28;i++)Verify(set.Where((x,j)=>i!=j).ToArray(),i);
 }
 void Update(int i,int dir){
   int x=a[i];
   for(int j=0;j<i;j++){
     int t=Math.Abs(a[j]-x); if(t>431)t=863-t;
     freq[Math.Min(c,h[t])]--;h[t]+=dir;freq[Math.Min(c,h[t])]++;
   }
 }
 void Node(int offset,int left,int m){
   nodes++;
   if(left==0){
     count++;
     if(m>=28 && Upper(0)>=goal)Verify(a.Take(m).ToArray(),0);
     return;
   }
   int size=0;
   for(int i=offset;i<=216-left;i++){
     if(size!=blocks[i].Length){
       size=blocks[i].Length;
       int s=Math.Min(28,left*size);
       if(m+s<28 || (m>=10 && Upper(s)<goal)){
         count+=choose[216-i,left];return;
       }
     }
     int u=m;
     foreach(int x in blocks[i]){a[u]=x;Update(u++,1);}
     Node(i+1,left-1,u);
     while(u>m)Update(--u,-1);
   }
 }
 public static void Run(){
  List<int[]> runs=new List<int[]>();List<int> run=new List<int>();
  for(int i=862;i>=0;i--){
    int v=1;for(int j=0;j<431;j++)v=(v*i)%863;
    if(v==862)run.Add(i);
    else if(run.Count!=0){runs.Add(run.ToArray());run.Clear();}
  }
  if(runs.Count!=216)throw new Exception();
  blocks=runs.OrderByDescending(b=>b.Length).ThenBy(b=>(b[0]*137)%863).ToArray();
  for(int i=0;i<=216;i++){
    choose[i,0]=1;for(int j=1;j<=Math.Min(i,9);j++)choose[i,j]=choose[i-1,j]+choose[i-1,j-1];
  }
  for(int r=4;r<=9;r++){
   long count=0,nodes=0,refined=0;
   Parallel.For(0,217-r,new ParallelOptions{MaxDegreeOfParallelism=8},i=>{
     var z=new Stress();z.c=28-r;z.goal=7146-32*z.c-112;
     int m=0;foreach(int x in blocks[i]){z.a[m]=x;z.Update(m++,1);}
     z.Node(i+1,r-1,m);
     System.Threading.Interlocked.Add(ref count,z.count);
     System.Threading.Interlocked.Add(ref nodes,z.nodes);
     System.Threading.Interlocked.Add(ref refined,z.refined);
   });
   if(count!=choose[216,r])throw new Exception("coverage");
   Console.WriteLine("r {0} covers {1} nodes {2} refinement {3} passed",r,count,nodes,refined);
  }
 }
}



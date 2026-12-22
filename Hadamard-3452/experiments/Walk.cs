using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
public class Walk {
 const int n=863;
 static int[][] sizes={new[]{4,5,28},new[]{1,14,25},new[]{5,13,25},new[]{4,19,21},new[]{7,12,25},new[]{14,16,19}};
 static void Run(int id,string dir){
 int g=0,seed=54000+id;
 Random rng=new Random(seed);
 int[] L=Enumerable.Repeat(-1,n).ToArray();
 for(int i=0;i<n;i++) L[i*i%n]=1;
 int[] Q=Enumerable.Range(0,n).Where(i=>L[i]<0).ToArray();
 string input=File.ReadAllLines(Path.Combine(dir,"starts.txt"))[id%3];
 int[][] A=new int[4][];A[0]=L;
 int[][] F=new int[3][];
 for(int j=0;j<3;j++){
 A[j+1]=(int[])L.Clone(); F[j]=input.Split((char)59)[j].Split((char)44).Select(int.Parse).ToArray();
 foreach(int x in F[j]) A[j+1][x]=1;
 }
 int[] tmp=new int[432];int[] C=new int[432],D=new int[432];int E=0;
 for(int t=1;t<=431;t++){
 foreach(var a in A)for(int i=0;i<n;i++)C[t]+=a[i]*a[(i+t)%n];
 C[t]/=4;E+=C[t]*C[t];}
 int[] bestC=new int[432];int initial=E,best=E;string saved=input,trace="";Array.Copy(C,bestC,432); int[] taboo=new int[n];
 for(int step=0;step<1800;step++){
 if(step>0 && step%150==145 && saved!=""){F=saved.Split((char)59).Select(z=>z.Split((char)44).Select(int.Parse).ToArray()).ToArray();for(int j=0;j<3;j++){A[j+1]=(int[])L.Clone();foreach(int x in F[j]) A[j+1][x]=1;} E=best;Array.Copy(bestC,C,432);} int low=int.MaxValue,bj=0,bk=0,by=0;
 int trials=step%150>=145?1:1200;
 for(int u=0;u<trials;u++){
 int j=rng.Next(3),k=rng.Next(F[j].Length),x=F[j][k],y;
 int[] a=A[j+1];do{y=Q[rng.Next(431)];}while(a[y]>0 || taboo[y]>step);
 int m=Math.Abs(x-y);m=Math.Min(m,n-m);
 int e=0;
 for(int t=1;t<=431;t++){
 int z=C[t]+((a[y+t>=n?y+t-n:y+t]+a[y<t?y-t+n:y-t]-a[x+t>=n?x+t-n:x+t]-a[x<t?x-t+n:x-t])>>1)-(t==m?1:0);
 D[t]=z;e+=z*z;if(e>=low)break;}
 if(e<low){low=e;bj=j;bk=k;by=y;Array.Copy(D,tmp,432);}
 }
 taboo[F[bj][bk]]=step+4+rng.Next(13); Array.Copy(tmp,C,432);E=low;A[bj+1][F[bj][bk]]=-1;A[bj+1][by]=1;F[bj][bk]=by;
 if(E<best){best=E;Array.Copy(C,bestC,432);saved=string.Join(";",F.Select(f=>string.Join(",",f)));trace+=step+":"+16*E+" ";}
 }
 File.WriteAllText(Path.Combine(dir,id+".txt"),g+" "+seed+" "+initial*16+" "+best*16+"\n"+saved+"\n"+trace);
 }
 public static void Go(string dir,int start,int end){Parallel.For(start,end,new ParallelOptions{MaxDegreeOfParallelism=8},i=>Run(i,dir));}
}


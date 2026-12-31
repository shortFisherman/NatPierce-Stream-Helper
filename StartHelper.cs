using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;
class StartHelper {
 [STAThread] static void Main(){
 try {
 string dir=AppDomain.CurrentDomain.BaseDirectory;
 string script=Path.Combine(dir,"stream.pyw");
 var start=new ProcessStartInfo(@"C:\Program Files\Python312\pythonw.exe","-E -X utf8 \""+script+"\"");
 start.WorkingDirectory=dir;start.UseShellExecute=false;
 start.RedirectStandardError=true;start.CreateNoWindow=true;
 using(var child=Process.Start(start)){
 if(child.WaitForExit(2400)&&child.ExitCode!=0){
 string msg=child.StandardError.ReadToEnd();
 throw new Exception("启动失败，退出码 "+child.ExitCode+"\n"+msg.Substring(0,Math.Min(msg.Length,600)));
 }
 }
 }catch(Exception e){MessageBox.Show(e.Message,"皎月连串流助手",MessageBoxButtons.OK,MessageBoxIcon.Error);}
 }
}

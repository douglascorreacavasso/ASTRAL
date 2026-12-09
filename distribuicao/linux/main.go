// File-manager launcher. It never prompts on stdin or runs a console installer.
package main
import("os";"os/exec";"path/filepath")
func main(){p,e:=os.Executable();if e!=nil{return};root:=filepath.Dir(p);args:=append([]string{filepath.Join(root,"distribuicao","launch-posix.sh")},os.Args[1:]...);c:=exec.Command("sh",args...);c.Dir=root;_ = c.Run()}

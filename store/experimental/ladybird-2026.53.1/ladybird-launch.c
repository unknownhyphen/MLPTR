/* SPDX-License-Identifier: MIT — package-local X11 launcher. */
#define ROOT "/apps/ladybird/2026.53.1"
#define EXEC ROOT "/opt/ladybird/bin/ladybird"
static long call3(long nr,long a,long b,long c){long r;__asm__ volatile("syscall":"=a"(r):"0"(nr),"D"(a),"S"(b),"d"(c):"rcx","r11","memory");return r;}
__attribute__((used,noreturn)) static void launch(long *initial){
 char *const env[]={"HOME=/home/user","PATH=" ROOT "/opt/ladybird/bin:" ROOT "/opt/ladybird/libexec:/bin:/apps/.commands","LANG=C.UTF-8","DISPLAY=:0","QT_QPA_PLATFORM=xcb","QT_PLUGIN_PATH=" ROOT "/opt/ladybird/Qt6/plugins","LD_LIBRARY_PATH=" ROOT "/opt/ladybird/lib:" ROOT "/usr/lib/x86_64-linux-gnu:" ROOT "/usr/lib/x86_64-linux-gnu/pulseaudio","XDG_DATA_DIRS=" ROOT "/usr/share:" ROOT "/opt/ladybird/share","FONTCONFIG_FILE=" ROOT "/etc/ladybird-fonts.conf","LOCPATH=" ROOT "/usr/lib/locale",0};
 char **argv=(char**)(initial+1),*args[64]={EXEC};long argc=initial[0];
 if(argc>=1&&argc<=60){for(long i=1;i<argc;++i)args[i]=argv[i];args[argc]=0;call3(59,(long)EXEC,(long)args,(long)env);}
 static const char msg[]="Ladybird: package-local exec failed.\n";call3(1,2,(long)msg,sizeof(msg)-1);call3(60,126,0,0);__builtin_unreachable();}
__asm__(".text\n.global _start\n.type _start,@function\n_start:\nmov %rsp,%rdi\nand $-16,%rsp\ncall launch\n.size _start,.-_start\n.section .note.GNU-stack,\"\",@progbits\n");

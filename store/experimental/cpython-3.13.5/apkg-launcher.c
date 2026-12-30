/* SPDX-License-Identifier: MIT
 * Start the package-local, unchanged CPython with its private library path.
 * Achernar resolves the ELF PT_INTERP through its version-directory scope. */
#include <unistd.h>
#include <stdio.h>
#define ROOT "/apps/python/3.13.5"
#define LIBPATH ROOT "/opt/mlptr/python/lib:" ROOT "/lib/x86_64-linux-gnu"
#define PYTHON ROOT "/usr/bin/python3.13"
int main(int argc,char **argv)
{
    static char *const env[]={
        "PYTHONHOME=" ROOT "/usr",
        "PYTHONDONTWRITEBYTECODE=1",
        "PYTHON_BASIC_REPL=1",
        "LD_LIBRARY_PATH=" LIBPATH,
        "HOME=/home/user",
        "PATH=/bin",
        "LC_ALL=C",
        "TERM=dumb",
        "PYTHONTZPATH=" ROOT "/usr/share/zoneinfo",
        NULL
    };
    char *args[66]={PYTHON,"-B"};
    if(argc<1||argc>62)return 2;
    int n=2;
    if(argc==1)args[n++]="-i";
    else for(int i=1;i<argc;i++)args[n++]=argv[i];
    args[n]=NULL;
    execve(PYTHON,args,env);
    perror("Python package exec");
    return 126;
}

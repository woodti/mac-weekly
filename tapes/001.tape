# 在 Linux 源码根目录录制：git clone --depth 1 https://github.com/torvalds/linux.git
Output "001.gif"
Source "tapes/_style.tape"
Set Height 640
Hide
Type "export PS1='$ ' TIMEFORMAT='real %Rs' && find . -name '*.c' >/dev/null && clear"
Enter
Sleep 2s
Show
Type "time find . -name '*.c' -type f | wc -l"
Enter
Sleep 1.5s
Type "time fd -e c -t f | wc -l"
Enter
Sleep 1.5s
Type "fd '*.c'"
Enter
Sleep 4s

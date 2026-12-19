// 把仓库根目录的 media/ 复制到 public/media/，正文里的动图和截图直接用
import { cpSync, rmSync } from 'node:fs';
rmSync('public/media', { recursive: true, force: true });
cpSync('../media', 'public/media', { recursive: true });
console.log('已同步 media/');

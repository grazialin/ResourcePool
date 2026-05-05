#!/bin/bash
# ResourcePool — 一次性初始化脚本
#
# 做了什么：
#   1. 在 tools/.venv/ 创建 Python 虚拟环境并安装依赖
#   2. 把 launchd plist 模板填上你的项目路径，准备好供 launchctl load
#   3. 提示后续可选步骤（API key、age 加密、安装 gh、构建 .app）
set -euo pipefail

PROJECT="$(cd "$(dirname "$0")" && pwd)"
VENV="$PROJECT/tools/.venv"

echo "→ ResourcePool 初始化于 $PROJECT"
echo

# Python venv
if [ ! -d "$VENV" ]; then
  echo "→ 创建 Python 虚拟环境"
  python3 -m venv "$VENV"
fi

echo "→ 安装依赖"
"$VENV/bin/pip" install -q -r "$PROJECT/tools/requirements.txt"
"$VENV/bin/pip" install -q flask pywebview 'pyobjc-framework-Cocoa>=10.0' 'pyobjc-framework-WebKit>=10.0' Pillow

# Make rp executable
chmod +x "$PROJECT/tools/rp"
chmod +x "$PROJECT/tools/daily-reminder.sh"
chmod +x "$PROJECT/tools/app/build_app.sh"

# Generate the user's launchd plist from template
TEMPLATE="$PROJECT/tools/com.resourcepool.daily.plist.template"
PLIST_OUT="$PROJECT/tools/com.resourcepool.daily.plist"
if [ -f "$TEMPLATE" ]; then
  sed "s|{{PROJECT_PATH}}|$PROJECT|g" "$TEMPLATE" > "$PLIST_OUT"
  echo "→ 生成 $PLIST_OUT"
fi

echo
echo "✓ 初始化完成。"
echo
echo "下一步建议（按需）："
echo
echo "  1. 加 alias 让 rp 命令全局可用："
echo "     echo 'alias rp=\"$PROJECT/tools/rp\"' >> ~/.zshrc && source ~/.zshrc"
echo
echo "  2. 启用 LLM 触达建议（去 https://console.anthropic.com 申请 key）："
echo "     echo 'export ANTHROPIC_API_KEY=\"sk-ant-...\"' >> ~/.zshrc"
echo
echo "  3. 启用每日 9:00 自动提醒（macOS launchd）："
echo "     cp $PLIST_OUT ~/Library/LaunchAgents/"
echo "     launchctl load ~/Library/LaunchAgents/com.resourcepool.daily.plist"
echo "     注意：若项目在 ~/Desktop / ~/Documents 等受保护目录，"
echo "          launchd 会被 macOS 阻挡。建议放在 ~/ResourcePool。"
echo
echo "  4. 启用 age 加密（保护敏感笔记）："
echo "     brew install age"
echo "     $PROJECT/tools/rp encrypt --init"
echo "     重要：备份 $PROJECT/tools/.age-key.txt，丢了就解不开了。"
echo
echo "  5. 构建 macOS .app（图形界面）："
echo "     $PROJECT/tools/app/build_app.sh"
echo "     双击生成的 ResourcePool.app 打开（首次需要右键→打开绕过 Gatekeeper）"
echo

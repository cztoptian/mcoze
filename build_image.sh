#!/bin/bash

#now=`date -d today +"%Y-%m-%d-%H-%M-%S"`
now="2026-2-2-00-00-00"
#img=luffy-repos-registry.cn-beijing.cr.aliyuncs.com/luffy_dev/luffy-api:$now
img=crpi-enkafk8r38f29pgn.cn-shanghai.personal.cr.aliyuncs.com/leafer/luffy-api:$now
#img=crpi-enkafk8r38f29pgn.cn-shanghai.personal.cr.aliyuncs.com/leafer/luffy-api:python-3.12-slim-libgl1

docker build -t $img .

echo "--------- not push ----------"


rs="last build ok: \n$img\n"

echo -e "$rs"
echo -e "$rs" >> ~/last_build.txt

# docker tag c6cd4457f6d8 crpi-pnkjdor0pzmncugn.cn-hangzhou.personal.cr.aliyuncs.com/czbell/luffy-coze-plugins:2026-1-18-00-00-00
# docker push crpi-pnkjdor0pzmncugn.cn-hangzhou.personal.cr.aliyuncs.com/czbell/luffy-coze-plugins:2026-1-18-00-00-00
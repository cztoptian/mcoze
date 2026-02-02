#FROM crpi-enkafk8r38f29pgn.cn-shanghai.personal.cr.aliyuncs.com/leafer/base_image:python-3.12-slim
#FROM crpi-enkafk8r38f29pgn.cn-shanghai.personal.cr.aliyuncs.com/leafer/luffy-api:python-3.12-slim-libgl1
#FROM crpi-enkafk8r38f29pgn.cn-shanghai.personal.cr.aliyuncs.com/leafer/luffy-api:2025-12-13-16-40-14
FROM crpi-pnkjdor0pzmncugn.cn-hangzhou.personal.cr.aliyuncs.com/czbell/luffy-coze-plugins:2025-12-23-00-00-00
#RUN ln -fs /usr/share/zoneinfo/Asia/Shanghai /etc/localtime \
#    && dpkg-reconfigure -f noninteractive tzdata
#
RUN apt-get update
RUN apt-get install -y wget xz-utils
#    libgl1 libglib2.0-0 libgomp1 \
# && rm -rf /var/lib/apt/lists/*


ENV TZ=Asia/Shanghai

WORKDIR /opt/app/
RUN rm -rf *

RUN pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple
RUN python --version && uv --version

COPY . .
RUN uv pip install --system -r requirement.txt -i https://pypi.tuna.tsinghua.edu.cn/simple && uv cache clean

# https://nodejs.org/dist/v24.13.0/node-v24.13.0-linux-x64.tar.xz
RUN wget https://nodejs.org/dist/v24.13.0/node-v24.13.0-linux-x64.tar.xz
RUN tar -xvf node-v24.13.0-linux-x64.tar.xz

RUN ln -s /opt/app/node-v24.13.0-linux-x64/bin/node /usr/local/bin/node
RUN ln -s /opt/app/node-v24.13.0-linux-x64/bin/npm /usr/local/bin/npm
RUN npm config set registry https://registry.npmmirror.com/

# RUN npm install

RUN npm install --registry=https://registry.npmmirror.com/

RUN chmod +x /opt/app/run.sh
CMD ["/opt/app/run.sh"]

# BACnet Workbench Client 0.3.1

Dockerでホストする独立したBACnetクライアントです。ログイン・ユーザー権限はありません。
IPv4、IPv6 normal node、BACnet/SC、ネイティブMS/TPを共有コアで提供します。
サーバーのHTTP APIを代理利用せず、クライアント自身が通信します。

## 起動

```bash
git clone https://github.com/youkan-man/app-bacnet-client.git
cd app-bacnet-client
docker compose up --build -d
```

GUIは `http://<アプリホストのIP>:8081`。既定のWeb listenは `0.0.0.0:8081`、
BACnet/UDPは独立した `0.0.0.0:47809`、Device IDは100002です。
同一ホストでは `http://127.0.0.1:8081` でも開けます。ログイン操作は不要です。
初回の通信開始は手動です。

## Web公開先とBACnet接続先は別設定

「接続・ネットワーク」で次の3つを区別します。

- Web公開先：GUI/APIのHTTP listen先。`WORKBENCH_HOST` / `WORKBENCH_PORT` で設定。
- BACnet側の接続：コンテナから見えるNIC、ローカルIP/UDPポート、方式、BBMD/SC/シリアル設定。
- 遠隔機器の宛先：保存済み接続先、直接入力するIP/DNS名またはMAC、Device ID。

名前付き接続先は稼働中に保存・編集・削除でき、「使用」で操作画面へ反映します。
宛先の変更だけなら、WebもBACnetも停止しません。選択はブラウザーごとです。
IPv4/IPv6のDNS名は各要求で解決します。失敗した書込みを別IPへ自動再送しません。

BACnetのローカルNICや方式を変更するときは「通信設定を適用」を使います。
Web画面は維持し、BACnetだけを停止・再接続します。新しい接続が起動できないときは
旧設定を保存したまま、元の接続への復旧を試みます。COV監視は終了し、書込解除はリセットされます。
揮発値はプロファイルの初期値へ戻るため、対象と運転状況を確認してください。

宛先CIDR制限は任意で、空配列が制限なしです。従来のvolumeにloopback/CIDR設定が
残っている場合は、フォームでNICを選び、不要なCIDR制限を外して適用できます。
再ビルド・アプリプロセス再起動は不要です。

遠隔機器のIPをローカルbind欄へ指定しないでください。ローカルNICはホストまたは
コンテナに存在するものだけです。別ネットワークにはOSルート/VPN/ファイアウォールと、
探索方式に応じたBBMD/Foreign Device設定が必要です。アプリはホストのルートを勝手に変更しません。

## MS/TP

イメージには固定コミットのbacnet-stackからビルドしたネイティブ補助プログラムと
対応するソースを同梱します。`privileged` は使わず、明示的なデバイスとグループだけを渡します。

```bash
BACNET_MSTP_DEVICE=/dev/ttyUSB0 BACNET_MSTP_GID=20 \
docker compose -f compose.yaml -f compose.mstp.yaml up --build -d
```

GIDは実際のシリアルデバイス所有グループへ合わせてください。
「接続・ネットワーク」でMS/TP、`/dev/bacnet-mstp`、自局MAC、速度を設定します。
実際のtoken/CRC/APDUを使うPTY試験はありますが、物理RS-485配線・電気特性や
メーカー実機での適合性を保証するものではありません。

## SC・運用

SCはTLS相互認証を行うノードで、運用CA/ハブの自動配備はしません。
`compose.sc.yaml` で証明書ディレクトリを指定し、証明書画面を使用してください。
通信証明書はBACnetの機能であり、GUIログインではありません。

到達できる利用者は全操作を実行できます。LANからのアクセスをlocalhostに制限しませんが、
公開先のファイアウォールと閉域ネットワークを管理してください。既定Host許可は `*`、
同一Origin・入力検証・書込み確認は維持します。ログインやロールを再導入しません。

## 検証・制限

コアは `core.lock.json` と `pyproject.toml` で不変コミットに固定します。
CIはクライアントAPI、Docker・ネイティブ補助プログラム、独立コンテナ間の探索・読取りを検証します。
共有コアでLAN HTTP、動的宛先、DNS、再bind失敗時復旧、実ブラウザーと通信試験を実行します。

[対応範囲](docs/COVERAGE.md)を参照してください。全標準機能、全リンク/ルーター動作、
メーカー実機の相互運用、135.1/BTL認証は完了扱いにしていません。
接続先一覧はSQLiteに保存されますが、現在のWorkbenchスナップショットには含まれません。

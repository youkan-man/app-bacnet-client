# BACnet Workbench Client

Dockerで動作する、実BACnet/IP IPv4・IPv6・BACnet/SC通信を行うクライアントです。ブラウザーGUIから機器探索、オブジェクト参照、プロパティ読書き、COV監視、サービス送信、Vendor拡張設定を操作します。

**この版は標準機能の全実装・BTL認証済み製品ではありません。** 対応範囲はGUIの「機能カタログ」と共有コアの `docs/COVERAGE.md` に区分しています。送信スキーマが存在することと、受信側のサービス実装・適合試験合格は別です。

## 0.2で追加した操作

ログインとviewer／operator／admin権限、セッション別の書込解除を追加しました。
「運用サービス」でアラーム取得・確認、週間スケジュールと日付例外、Calendar、
TrendLogのReadRange、Fileの読書きを操作できます。「保守・証明書」では
WorkbenchスナップショットとBACnet/SC証明書を管理します。
スナップショットはBACnet標準のDevice Backup/Restoreプロトコルそのものではありません。

サーバー側の永続File／TrendLog、HMAC監査チェーン、SCハブ切替とIPv6通信は、
同じ固定コアに含まれます。各機能は相手機器の対応範囲と権限に従います。

## 起動

Linux Docker EngineとDocker Composeを使用します。初期設定はローカルホストのみで、BACnet通信は手動開始です。

~~~bash
git clone --branch feat/bacnet-workbench https://github.com/youkan-man/app-bacnet-client.git
cd app-bacnet-client
docker compose up --build -d
~~~

ブラウザーで `http://127.0.0.1:8081` を開きます。Device IDは100002、BACnet/UDPは `127.0.0.1:47809` です。「通信を開始」を押し、探索先に試験対象のアドレスを入力してください。

同じホストでサーバー版を起動した場合、探索先は `127.0.0.1:47808` です。クライアントとサーバーは別Device ID・別UDPポートを使います。同じポートを二重にbindしないでください。

## 実機ネットワークへの接続

「通信を停止」してから「プロファイル」を編集します。`network.address` にホストの実IPv4アドレスとサブネットを、`allowed_networks` に通信を許可するCIDRを設定します。例:

~~~json
{
  "address": "192.0.2.10/24:47809",
  "mode": "normal",
  "allowed_networks": ["192.0.2.0/24"],
  "allow_broadcast": false,
  "timeout_seconds": 5.0
}
~~~

これはネットワーク部分の例です。192.0.2.0/24は説明用なので、実環境の値に置き換えてください。保存後に通信を再開します。

初期状態ではユニキャスト探索です。ブロードキャスト探索には `allow_broadcast: true` と探索先 `*` を明示してください。Foreign Device/BBMD設定はライブラリ経由で提供しますが、多拠点での相互接続試験は別途必要です。MS/TP機器へは検証済みのBACnet/IPルーターを用いる構成を検討してください。この版自身はシリアルMS/TPドライバーを実装しません。

## 読取り・書込み・監視

探索結果の「参照」から対象Deviceのオブジェクトを取得できます。選択したオブジェクトのプロパティ、配列インデックス、現在値を確認し、複数読取りも実行できます。

書込みは「書込ロック解除」で600秒間有効化したうえで、対象・JSON値・優先順位を確認して実行します。優先値の解除はチェックボックスでBACnet Nullを送ります。優先順位6は予約用途のため通常操作では選択できません。

COV監視は登録・自動更新・取消しを行い、受信した数値をトレンド表示します。監視トレンドは実際に受信した値であり、サンプル値の自動生成や模擬成功は行いません。操作・通知履歴の保持上限は10000件です。

「サービス実行」では、インストール済みスタックのサービススキーマを使用してJSON要求を送信します。確認なしサービスは送信済みと応答確認済みを区別します。書込みタイムアウト時は適用結果が不明です。値を読んで確認し、自動的に再送しないでください。

## BACnet/SC・IPv6

BACnet/SCは `network.transport: "sc"` と安定したVMAC／Device UUID、
許可CIDR内のprimary／failover WSSハブを指定します。証明書用volume設定は次を利用します。

~~~bash
docker compose -f compose.yaml -f compose.auth.yaml -f compose.sc.yaml up -d
~~~

通信停止中にGUIでCSRを作成し、運用CAで署名した証明書とissuerを有効化します。
秘密鍵はHTTP応答・プロファイル・スナップショットへ含めません。
TLS 1.3・相互認証を使用し、接続失敗時に平文へフォールバックしません。
自動CA・本番ハブの配備は行いません。

IPv6は `network.transport: "ipv6"`、`[::1]:47809` のようなアドレスと
IPv6許可CIDRを設定します。normal nodeを提供しますが、IPv6 BBMD/FDR、
実ネットワークのmulticast、Docker Desktopの相互運用は未検証です。

## 個別仕様の拡張

プロファイルの `vendors` でVendor ID、独自Object Type ID（128以上）、独自Property ID（512以上）、プリミティブ型を宣言します。GUIの追加フォームも利用できます。サーバーとクライアントに同じスキーマをロードしてください。

設定ファイルから任意のPython/JavaScriptや式は実行しません。登録済みVendorスキーマの変更にはプロセス再起動が必要です。独自の実行アルゴリズムやサービス処理は、コード拡張と試験を伴う別の実装です。

## 構成・バージョン固定

本リポジトリはクライアントの起動点、Docker設定、試験を所有します。通信・型検証・GUIの共有コアは `app-bacnet-server` の**不変のコミットSHA**へ固定し、`core.lock.json` と `pyproject.toml` に記録しています。

サーバーのHTTP APIは使用しません。クライアント自身がBACnet/IPのUDPまたはBACnet/SCのTLS接続を確立するので、第三者のBACnet機器へ独立して接続できます。

## 安全な運用

初期設定はloopback限定のローカル管理モードです。ログインを有効にするには、
先にnamed volumeへ管理者を作成してから認証用Composeを起動してください。
パスワードは対話入力し、イメージ・コマンド引数・Gitに埋め込みません。

~~~bash
docker compose run --rm client bacnet-account /var/lib/bacnet/users.json admin --role admin
docker compose -f compose.yaml -f compose.auth.yaml up -d
~~~

viewerは参照、operatorは通信・書込操作、adminは設定・バックアップ・証明書管理を担当します。
認証セッションはHttpOnly／SameSite Cookieで保持し、書込解除はセッションごとです。
アカウント変更後はアプリを再起動して読み直し、既存セッションを失効させます。

非loopbackへHTTPをbindする場合はアカウント設定とSecure Cookieが必須です。
HTTPSリバースプロキシ、明示的なHost/Origin許可とファイアウォールを構成してください。
BACnet/UDPや認証なしGUIをインターネットへ公開しないでください。

Host/Origin検証、JSON専用の変更API、CSRF対策ヘッダー、書込み確認、CIDR制限、非rootコンテナ、読み取り専用rootfsを備えますが、認証付き運用でもネットワーク隔離を省略しないでください。ホストネットワークはLinuxを前提とし、Docker Desktopのネットワーク互換性は未検証です。

## 開発と検証

~~~bash
python3.13 -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
pytest -q
bacnet-client
~~~

CIは依存コアの固定、API/GUI配布、Dockerビルド、非root起動、独立コンテナ間の実BACnet探索・読取りを検証します。試験結果はActionsの `bacnet-client-validation` アーティファクトへ保存します。

本番ホストへの自動デプロイやmainへの自動マージは行いません。

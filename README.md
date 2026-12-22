# BACnet Workbench Client

Dockerで動作する、実BACnet/IP IPv4・IPv6・BACnet/SC通信を行うクライアントです。ブラウザーGUIから機器探索、オブジェクト参照、プロパティ読書き、COV監視、サービス送信、Vendor拡張設定を操作します。

**この版は標準機能の全実装・BTL認証済み製品ではありません。** 対応範囲はGUIの「機能カタログ」と共有コアの `docs/COVERAGE.md` に区分しています。送信スキーマが存在することと、受信側のサービス実装・適合試験合格は別です。

## 0.2で追加した操作

ログイン・アカウント・ユーザー権限はありません。画面を開くとすべての操作を利用できます。
「運用サービス」でアラーム取得・確認、週間スケジュールと日付例外、Calendar、
TrendLogのReadRange、Fileの読書きを操作できます。「保守・証明書」では
WorkbenchスナップショットとBACnet/SC証明書を管理します。
スナップショットはBACnet標準のDevice Backup/Restoreプロトコルそのものではありません。

サーバー側の永続File／TrendLog、HMAC監査チェーン、SCハブ切替とIPv6通信は、
同じ固定コアに含まれます。各機能は相手機器の対応範囲と通信仕様に従います。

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
docker compose -f compose.yaml -f compose.sc.yaml up -d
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

## 接続範囲と運用

ログイン画面、ユーザーロール、アカウント設定、セッションCookieはありません。
接続できるブラウザー/APIクライアントは、構成・バックアップ・証明書管理を含む全操作を利用できます。
起動前のアカウント作成や認証用Composeは不要です。旧版の追加ComposeとCLIは削除されています。

既定のloopback公開を維持してください。LANへ公開する場合は `WORKBENCH_HOST` と
Host/Origin設定を明示し、信頼できる閉域ネットワークとファイアウォールで到達範囲を制限してください。
非loopbackへのbindにアカウントやSecure Cookieは要求しません。インターネットへの直接公開は避けてください。

書込解除はアプリ全体で共有する既定600秒の誤操作防止状態です。誰でも解除・再ロックでき、
通信停止でリセットします。ユーザー別の認可ではありません。個々の書込み確認、
JSON検証、Host/Origin検証、CIDR制限、非rootコンテナ、読み取り専用rootfsは残しています。
BACnet/SCの相互TLS証明書も、ログインではなく通信プロトコルの要件として維持します。

既存volumeの構成・永続データ・監査履歴を消す必要はありません。旧アカウントファイルは読み込みません。
ホストネットワークはLinuxを前提とし、Docker Desktopでのネットワーク互換性は未検証です。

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

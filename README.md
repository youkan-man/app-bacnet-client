# BACnet Workbench Client

Dockerで動作する、実BACnet/IP通信を行うクライアントです。ブラウザーGUIから機器探索、オブジェクト参照、プロパティ読書き、COV監視、サービス送信、Vendor拡張設定を操作します。

**この版は標準機能の全実装・BTL認証済み製品ではありません。** 対応範囲はGUIの「機能カタログ」と共有コアの `docs/COVERAGE.md` に区分しています。送信スキーマが存在することと、受信側のサービス実装・適合試験合格は別です。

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

## 個別仕様の拡張

プロファイルの `vendors` でVendor ID、独自Object Type ID（128以上）、独自Property ID（512以上）、プリミティブ型を宣言します。GUIの追加フォームも利用できます。サーバーとクライアントに同じスキーマをロードしてください。

設定ファイルから任意のPython/JavaScriptや式は実行しません。登録済みVendorスキーマの変更にはプロセス再起動が必要です。独自の実行アルゴリズムやサービス処理は、コード拡張と試験を伴う別の実装です。

## 構成・バージョン固定

本リポジトリはクライアントの起動点、Docker設定、試験を所有します。通信・型検証・GUIの共有コアは `app-bacnet-server` の**不変のコミットSHA**へ固定し、`core.lock.json` と `pyproject.toml` に記録しています。

サーバーのHTTP APIは使用しません。クライアント自身がBACnet/UDPをbindするので、第三者のBACnet機器へ独立して接続できます。

## 安全な運用

HTTP APIにログイン機構は含まれていません。初期設定のloopback公開を維持してください。別端末から操作する場合は、認証付きTLSリバースプロキシ、Host/Origin許可設定、ファイアウォールを構成してください。BACnet/UDPや認証なしGUIをインターネットへ公開しないでください。

Host/Origin検証、JSON専用の変更API、CSRF対策ヘッダー、書込み確認、CIDR制限、非rootコンテナ、読み取り専用rootfsを備えますが、これらはユーザー認証やBACnet/SC暗号化の代替ではありません。ホストネットワークはLinuxを前提とし、Docker Desktopのネットワーク互換性は未検証です。

## 開発と検証

~~~bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
pytest -q
bacnet-client
~~~

CIは依存コアの固定、API/GUI配布、Dockerビルド、非root起動、独立コンテナ間の実BACnet探索・読取りを検証します。試験結果はActionsの `bacnet-client-validation` アーティファクトへ保存します。

本番ホストへの自動デプロイやmainへの自動マージは行いません。

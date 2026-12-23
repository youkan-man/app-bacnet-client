# 対応範囲 — 0.5.2

固定コア: `9c7d7efd64ba898cfe9918c8273103d0b4bfad6a`

- [対応表](https://github.com/youkan-man/app-bacnet-server/blob/9c7d7efd64ba898cfe9918c8273103d0b4bfad6a/docs/COVERAGE.md)
- [動的接続先](https://github.com/youkan-man/app-bacnet-server/blob/9c7d7efd64ba898cfe9918c8273103d0b4bfad6a/docs/DYNAMIC-CONNECTIONS.md)
- [MS/TP](https://github.com/youkan-man/app-bacnet-server/blob/9c7d7efd64ba898cfe9918c8273103d0b4bfad6a/docs/MS-TP.md)
- [運用境界](https://github.com/youkan-man/app-bacnet-server/blob/9c7d7efd64ba898cfe9918c8273103d0b4bfad6a/docs/SECURITY.md)

Web公開先とBACnet側のNIC/宛先は独立です。ログイン・ユーザー権限はありません。
MS/TPはネイティブ実装を含みますが、物理RS-485や第三者機器の適合試験とは区別します。

全操作は接続・ネットワークで選択した宛先を共通利用します。操作ごとのアドレス入力と確認モーダルはありません。サーバーのホストデバイス管理はサーバー版の機能であり、本クライアントは遠隔機器の探索・操作を担当します。

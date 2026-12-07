# BrowserOS のための変更（Progate/vectorcraft の browseros）

storytold/vectorcraft の上に、BrowserOS の Rust の target（`wasm32-browseros-linux-musl`）で組むための変更を足したブランチ。
使う側は Progate/packages の `packages/browser-illustrator/native/Cargo.toml` で、このブランチのコミットを rev で指す。

## 変更

### `cfg(target_arch = "wasm32")` はブラウザーの wasm を指す

上流は wasm32 をすべてブラウザーとして扱い、wasm-bindgen・web-sys の経路を選ぶ。BrowserOS は wasm32 だが、スレッド・
ファイル・時計が Linux の syscall で動くので、Linux と同じネイティブの経路を通す。`.rs` と `Cargo.toml` の
`target_arch = "wasm32"` を `all(target_arch = "wasm32", target_os = "unknown")` に変える。変換は手で直さず
`browseros/narrow-wasm-cfg.py` でかける（Progate/craft-libs の browseros-* と同じスクリプト）。

### craft-libs は Progate/craft-libs の `browseros-vectorcraft`

craft-libs の依存を、同じ変換をかけた Progate/craft-libs の `browseros-vectorcraft` のコミットへ向ける。

## 上流に合わせて上げるとき

storytold の新しいコミットをこのブランチに merge し（rebase しない）、コンフリクトは上流の側を取ってから
`python3 browseros/narrow-wasm-cfg.py` をかけ直して commit する。craft-libs の rev が変わったら、Progate/craft-libs の
`browseros-vectorcraft` も同じ手順で上げてから Cargo.toml の rev を揃える。

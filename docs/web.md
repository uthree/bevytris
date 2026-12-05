# Browser build

The browser version uses WebGPU. Click **Play** before using the in-game
keyboard or gamepad controls. The browser keeps settings and progress in
local storage. The web build lists the character packs present at compile
time and downloads their images and voices when the game needs them.

## Run locally

Run these commands at the repository root in Bash. Install Rust and Python
3 first. The wasm-bindgen CLI version must match the crate in `Cargo.lock`.

```bash
rustup target add wasm32-unknown-unknown
version=$(awk '/^name = "wasm-bindgen"$/{ getline; gsub(/"/, "", $3); print $3 }' Cargo.lock)
cargo install wasm-bindgen-cli --locked --version "$version"
cargo build --locked --release --target wasm32-unknown-unknown
mkdir -p target/pages
cp web/index.html web/play.js LICENSE target/pages/
cp -R assets target/pages/
wasm-bindgen --target web --no-typescript --out-dir target/pages \
  target/wasm32-unknown-unknown/release/bevytris.wasm
python3 -m http.server 8000 --directory target/pages
```

Open [localhost:8000](http://localhost:8000). Serve the files over HTTP
so the browser can fetch the WebAssembly module and assets.

## Publish

In the repository's **Settings → Pages**, set **Source** to **GitHub Actions**.
The [Pages workflow](../.github/workflows/pages.yml) checks the site build in
pull requests and deploys it from `main`.

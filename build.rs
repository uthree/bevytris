use std::{env, fs, io, path::Path};

fn main() -> io::Result<()> {
    if env::var("CARGO_CFG_TARGET_ARCH").as_deref() != Ok("wasm32") {
        return Ok(());
    }

    // A static HTTP server cannot list directories. Embed the metadata and
    // filenames so the browser can load the actual images and voices on demand.
    let root = Path::new("assets/characters");
    println!("cargo:rerun-if-changed={}", root.display());
    let mut packs = Vec::new();
    for entry in root.read_dir()? {
        let entry = entry?;
        let id = entry.file_name().to_string_lossy().into_owned();
        let dir = entry.path();
        let metadata = dir.join("metadata.json");
        if !entry.file_type()?.is_dir() || id.starts_with('.') || !metadata.is_file() {
            continue;
        }
        let mut assets = Vec::new();
        for folder in ["images", "voices"] {
            let path = dir.join(folder);
            if !path.is_dir() {
                continue;
            }
            for file in path.read_dir()? {
                let file = file?;
                if file.file_type()?.is_file() {
                    assets.push(format!("{folder}/{}", file.file_name().to_string_lossy()));
                }
            }
        }
        assets.sort_unstable();
        packs.push((id, fs::read_to_string(metadata)?, assets));
    }
    packs.sort_unstable_by(|a, b| a.0.cmp(&b.0));

    let mut manifest = String::from("&[\n");
    for (id, metadata, assets) in packs {
        manifest.push_str(&format!("({id:?}, {metadata:?}, &{assets:?}),\n"));
    }
    manifest.push_str("]\n");
    let out = env::var_os("OUT_DIR").ok_or_else(|| io::Error::other("OUT_DIR is missing"))?;
    fs::write(Path::new(&out).join("web_characters.rs"), manifest)
}

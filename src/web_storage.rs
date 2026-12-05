use bevy::log::warn;
use serde::{Serialize, de::DeserializeOwned};

fn storage() -> Option<web_sys::Storage> {
    web_sys::window()?.local_storage().ok().flatten()
}

pub fn load<T: DeserializeOwned>(key: &str) -> Option<T> {
    let storage = storage()?;
    let text = storage.get_item(key).ok().flatten()?;
    match ron::from_str(&text) {
        Ok(value) => Some(value),
        Err(err) => {
            if storage.set_item(&format!("{key}.bak"), &text).is_err() {
                warn!("could not back up {key}");
            }
            warn!("could not parse {key}: {err}; using defaults");
            None
        }
    }
}

pub fn save(key: &str, value: &impl Serialize) {
    let Some(storage) = storage() else {
        warn!("browser storage is unavailable; could not save {key}");
        return;
    };
    match ron::to_string(value) {
        Ok(text) => {
            if let Err(err) = storage.set_item(key, &text) {
                warn!("could not save {key}: {err:?}");
            }
        }
        Err(err) => warn!("could not serialize {key}: {err}"),
    }
}

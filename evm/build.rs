use std::{fs,env,path::Path};
fn main() {
    let source=include_str!("credit.rs");
    let start=source.find("/// Provisional EIP-8051 address").unwrap();
    let stop=source.find("/// EIP-8052 ").unwrap();
    fs::write(Path::new(&env::var("OUT_DIR").unwrap()).join("verifiers.rs"), &source[start..stop]).unwrap();
}

use evm::{executor::stack::*,backend::*,Config,ExitError,ExitSucceed};
use libcrux_ml_dsa::{ml_dsa_65,ml_dsa_87};
use std::{collections::BTreeMap,marker::PhantomData,io::{self,BufRead}};
use primitive_types::{H160,U256};
type PrecompileResult=Result<PrecompileOutput,PrecompileFailure>;
trait Precompile {fn execute(h:&mut impl PrecompileHandle)->PrecompileResult;}
pub struct Weight(u64);
impl Weight { fn from_parts(v:u64,_:u64)->Self{Self(v)} }
pub trait GasWeightMapping {fn weight_to_gas(w:Weight)->u64;}
mod pallet_evm {pub trait Config {type GasWeightMapping:super::GasWeightMapping;}}
struct Fixture;
impl pallet_evm::Config for Fixture {type GasWeightMapping=Fixture;}
impl GasWeightMapping for Fixture {fn weight_to_gas(w:Weight)->u64 {w.0/50_000}}
include!(concat!(env!("OUT_DIR"),"/verifiers.rs"));
struct Routes;
impl PrecompileSet for Routes {
 fn execute(&self,h:&mut impl PrecompileHandle)->Option<PrecompileResult>{
  match h.code_address().to_low_u64_be() {
   VERIFY_MLDSA65_ADDRESS=>Some(VerifyMlDsa65::<Fixture>::execute(h)),
   VERIFY_MLDSA87_ADDRESS=>Some(VerifyMlDsa87::<Fixture>::execute(h)),
   0x27=>Some(h.record_cost(17000).map_err(PrecompileFailure::from).and_then(|_|returned(word(false)))),
   0x28=>Some(h.record_cost(27000).map_err(PrecompileFailure::from).and_then(|_|returned(word(false)))),
   _=>None
  }
 }
 fn is_precompile(&self,a:H160,_:u64)->IsPrecompileResult{
  IsPrecompileResult::Answer{is_precompile:matches!(a.to_low_u64_be(),0x25..=0x28),extra_cost:0}
 }
}
fn main(){
 let cfg=Config::cancun();
 let addr=H160::from_low_u64_be(100);
 let user=H160::from_low_u64_be(101);
 let v=MemoryVicinity{gas_price:0.into(),origin:user,block_hashes:vec![],block_number:0.into(),block_coinbase:H160::zero(),block_timestamp:0.into(),block_difficulty:0.into(),block_gas_limit:30_000_000.into(),chain_id:1.into(),block_base_fee_per_gas:0.into(),block_randomness:None};
 for line in io::stdin().lock().lines(){
  let line=line.unwrap();
  let mut parts=line.split(',');
  let code=hex::decode(parts.next().unwrap()).unwrap();
  let input=hex::decode(parts.next().unwrap()).unwrap();
  let mut db=MemoryBackend::new(&v,BTreeMap::from([(addr,MemoryAccount{code,nonce:1.into(),balance:U256::zero(),storage:BTreeMap::new()})]));
  let state=MemoryStackState::new(StackSubstateMetadata::new(2000000,&cfg),&mut db);
  let mut vm=StackExecutor::new_with_precompiles(state,&cfg,&Routes);
  let (why,data)=vm.transact_call(user,addr,0.into(),input,2000000,vec![],vec![]);
  assert!(why.is_succeed(),"{why:?}");
  println!("{},{}",vm.used_gas(),hex::encode(data));
 }
}

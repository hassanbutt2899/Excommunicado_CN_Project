export const usd=n=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',...(n&&Math.abs(n)<0.01?{maximumSignificantDigits:4}:{})}).format(n);
export const qty=v=>new Intl.NumberFormat('en-US',{maximumFractionDigits:12}).format(v);
export const when=v=>v?new Date(v).toLocaleString():'—';
export const initial=name=>(name||'?').slice(0,1).toUpperCase();
// The API stores no wallet name or network, so these labels stay in this browser.
const key=address=>'excom.wallet.'+address;
export function walletLabels(address){
  try{return JSON.parse(localStorage.getItem(key(address)))||{}}catch{return {}}
}
export function saveWalletLabels(address,labels){
  try{localStorage.setItem(key(address),JSON.stringify(labels))}catch{/* storage disabled: labels are optional */}
}

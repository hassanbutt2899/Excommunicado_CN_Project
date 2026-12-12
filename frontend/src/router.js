import {createRouter,createWebHistory} from 'vue-router';
import {auth,restore,homeFor} from './store.js';
import Login from './views/Login.vue';
import Register from './views/Register.vue';
import Dashboard from './views/customer/Dashboard.vue';
import Trade from './views/customer/Trade.vue';
import WalletPage from './views/customer/Wallet.vue';
import Records from './views/Records.vue';
import Settings from './views/Settings.vue';
import EmployeeHome from './views/staff/EmployeeHome.vue';
import Users from './views/staff/Users.vue';
import AdminHome from './views/admin/AdminHome.vue';
import Market from './views/admin/Market.vue';
import Balances from './views/admin/Balances.vue';
import Audit from './views/admin/Audit.vue';

// meta.roles is only for navigation. The API enforces every permission itself.
const page=(path,component,title,roles)=>({path,component,meta:{title,roles}});
const router=createRouter({history:createWebHistory(),routes:[
  {path:'/login',component:Login,meta:{title:'Sign in',guest:true}},
  {path:'/register',component:Register,meta:{title:'Create account',guest:true}},
  page('/dashboard',Dashboard,'Overview',['user']),
  page('/trade',Trade,'Trade',['user']),
  page('/wallet',WalletPage,'Wallet',['user']),
  page('/employee',EmployeeHome,'Service desk',['employee']),
  page('/employee/customers',Users,'Customers',['employee']),
  page('/admin',AdminHome,'Control center',['admin']),
  page('/admin/users',Users,'People',['admin']),
  page('/admin/market',Market,'Market',['admin']),
  page('/admin/balances',Balances,'Balances & freezes',['admin']),
  page('/admin/audit',Audit,'Audit log',['admin']),
  page('/records',Records,'Activity',['user','employee','admin']),
  page('/settings',Settings,'Settings',['user','employee','admin']),
  {path:'/password',redirect:'/settings'},
  {path:'/:pathMatch(.*)*',redirect:'/login'},
]});
router.beforeEach(async to=>{
  if(!auth.ready) await restore();
  if(to.meta.guest) return auth.user?homeFor(auth.user.role):true;
  if(!auth.user) return '/login';
  if(to.meta.roles&&!to.meta.roles.includes(auth.user.role)) return homeFor(auth.user.role);
  return true;
});
export default router;

<script setup>
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import WalletCard from '../../components/WalletCard.vue';
import TradeForm from '../../components/TradeForm.vue';
import Balances from '../../components/Balances.vue';
import MarketTable from '../../components/MarketTable.vue';
import {useData} from '../../load.js';
const {coins,wallet,balances,loading,error,reload}=useData({coins:'/crypto/',wallet:'/wallets/',balances:'/wallets/exchange/balances'},{wallet:{}});
</script>
<template>
<div>
  <PageHead kicker="PRIVATE EXCHANGE / 02" title="Trade assets" text="Deposit, withdraw, convert and buy with simulated funds."/>
  <ErrorBar :message="error" @retry="reload"/>
  <WalletCard v-if="!wallet.is_connected" :wallet="wallet" @changed="reload"/>
  <div class="grid">
    <TradeForm :coins="coins" :connected="!!wallet.is_connected" @saved="reload"/>
    <Balances title="Exchange balances" text="Assets held in your account" :rows="balances" :coins="coins" :loading="loading" empty="No funded assets yet."/>
  </div>
  <MarketTable :coins="coins" :loading="loading"/>
</div>
</template>

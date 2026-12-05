<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("dashboard.title") }}</h2></div>
    <div v-if="d" class="cards">
      <div class="stat-card"><h3>{{ $t("dashboard.sales_today") }}</h3><p class="amount">{{ d.sales_today_count }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.sales_today_total") }}</h3><p class="amount">{{ d.sales_today_total }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.sales_outstanding") }}</h3><p class="amount">{{ d.sales_outstanding }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.purchases_outstanding") }}</h3><p class="amount">{{ d.purchases_outstanding }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.low_stock") }}</h3><p class="amount">{{ d.low_stock }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.near_expiry") }}</h3><p class="amount">{{ d.near_expiry_batches }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.expired") }}</h3><p class="amount">{{ d.expired_batches }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.products") }}</h3><p class="amount">{{ d.products }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.customers") }}</h3><p class="amount">{{ d.customers }}</p></div>
      <div class="stat-card"><h3>{{ $t("dashboard.suppliers") }}</h3><p class="amount">{{ d.suppliers }}</p></div>
    </div>
    <p v-else class="empty">{{ $t("common.loading") }}</p>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const d = ref<any>(null);
onMounted(async () => { d.value = await request("/reports/dashboard"); });
</script>

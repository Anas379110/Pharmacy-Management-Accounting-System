<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("reports.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("reports.cash") }}</h3>
      <div class="toolbar"><input v-model="day" type="date" @change="load" /></div>
      <div v-if="cash" class="table-wrap">
        <table>
          <thead><tr><th>{{ $t("common.method") }}</th><th>{{ $t("reports.received") }}</th><th>{{ $t("reports.paid_out") }}</th></tr></thead>
          <tbody>
            <tr v-for="m in methods" :key="m">
              <td>{{ $t("common." + m) }}</td><td>{{ cash.by_method[m].received }}</td><td>{{ cash.by_method[m].paid_out }}</td>
            </tr>
          </tbody>
        </table>
        <p><strong>{{ $t("reports.net") }}: {{ cash.net }}</strong></p>
      </div>
      <p class="form-actions">
        <button class="btn ghost" @click="dl('/reports/inventory.csv', 'inventory.csv')">{{ $t("reports.inventory_csv") }}</button>
        <button class="btn ghost" @click="dl('/reports/sales.csv', 'sales.csv')">{{ $t("reports.sales_csv") }}</button>
      </p>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request, download } = useApi();
const day = ref(new Date().toISOString().slice(0, 10));
const cash = ref<any>(null);
const methods = ["cash", "card", "transfer"];
async function load() { cash.value = await request(`/reports/cash-reconciliation?date=${day.value}`); }
async function dl(path: string, name: string) { await download(path, name); }
onMounted(load);
</script>

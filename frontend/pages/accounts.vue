<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("accounts.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("accounts.add_customer") }}</h3>
      <form @submit.prevent="saveCustomer" class="form-row">
        <label class="field"><span>{{ $t("common.name") }}</span><input v-model="cust.name" required /></label>
        <label class="field"><span>{{ $t("common.phone") }}</span><input v-model="cust.phone" /></label>
        <div class="form-actions"><button class="btn" type="submit">{{ $t("common.save") }}</button></div>
      </form>
    </div>
    <div class="panel">
      <h3>{{ $t("accounts.customers") }}</h3>
      <p v-if="!custRows.length" class="empty">{{ $t("accounts.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr><th>{{ $t("common.name") }}</th><th>{{ $t("common.total") }}</th><th>{{ $t("common.paid") }}</th><th>{{ $t("accounts.balance") }}</th></tr></thead>
          <tbody><tr v-for="c in custRows" :key="c.id"><td>{{ c.name }}</td><td>{{ c.total }}</td><td>{{ c.paid }}</td><td>{{ c.outstanding }}</td></tr></tbody>
        </table>
      </div>
    </div>
    <div class="panel">
      <h3>{{ $t("accounts.add_supplier") }}</h3>
      <form @submit.prevent="saveSupplier" class="form-row">
        <label class="field"><span>{{ $t("common.name") }}</span><input v-model="supp.name" required /></label>
        <label class="field"><span>{{ $t("common.phone") }}</span><input v-model="supp.phone" /></label>
        <label class="field"><span>{{ $t("accounts.company") }}</span><input v-model="supp.company" /></label>
        <div class="form-actions"><button class="btn" type="submit">{{ $t("common.save") }}</button></div>
      </form>
    </div>
    <div class="panel">
      <h3>{{ $t("accounts.suppliers") }}</h3>
      <p v-if="!suppRows.length" class="empty">{{ $t("accounts.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr><th>{{ $t("common.name") }}</th><th>{{ $t("common.total") }}</th><th>{{ $t("common.paid") }}</th><th>{{ $t("accounts.balance") }}</th></tr></thead>
          <tbody><tr v-for="s in suppRows" :key="s.id"><td>{{ s.name }}</td><td>{{ s.total }}</td><td>{{ s.paid }}</td><td>{{ s.outstanding }}</td></tr></tbody>
        </table>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const custRows = ref<any[]>([]);
const suppRows = ref<any[]>([]);
const cust = reactive({ name: "", phone: "" });
const supp = reactive({ name: "", phone: "", company: "" });
async function load() {
  custRows.value = await request("/reports/customer-balances");
  suppRows.value = await request("/reports/supplier-balances");
}
async function saveCustomer() {
  await request("/customers", { method: "POST", body: JSON.stringify(cust) });
  cust.name = ""; cust.phone = ""; await load();
}
async function saveSupplier() {
  await request("/suppliers", { method: "POST", body: JSON.stringify(supp) });
  supp.name = ""; supp.phone = ""; supp.company = ""; await load();
}
onMounted(load);
</script>

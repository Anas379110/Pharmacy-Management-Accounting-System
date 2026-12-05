<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("sales.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("sales.new") }}</h3>
      <div class="form-row">
        <label class="field"><span>{{ $t("sales.customer") }}</span>
          <select v-model="customer"><option :value="null">{{ $t("common.walkin") }}</option><option v-for="c in customers" :key="c.id" :value="c.id">{{ c.name }}</option></select>
        </label>
        <label class="field"><span>{{ $t("sales.scan") }}</span><input v-model="barcode" @keyup.enter="addByBarcode" /></label>
      </div>
      <p v-if="scanError" class="flash err">{{ scanError }}</p>
      <div class="table-wrap" v-if="items.length">
        <table>
          <thead><tr><th>{{ $t("products.name") }}</th><th>{{ $t("sales.qty") }}</th><th>{{ $t("sales.price") }}</th><th>{{ $t("sales.line_total") }}</th><th></th></tr></thead>
          <tbody>
            <tr v-for="(it, i) in items" :key="i">
              <td>{{ it.product_name }}</td>
              <td><input v-model.number="it.quantity" type="number" min="1" style="width:5rem" /></td>
              <td><input v-model="it.unit_price" type="number" step="0.01" min="0" style="width:7rem" /></td>
              <td>{{ (it.quantity * it.unit_price).toFixed(2) }}</td>
              <td><button class="btn ghost" @click="items.splice(i, 1)">{{ $t("sales.remove") }}</button></td>
            </tr>
          </tbody>
        </table>
        <p><strong>{{ $t("common.total") }}: {{ total.toFixed(2) }}</strong></p>
        <div class="form-actions"><button class="btn" @click="create" :disabled="saving || !items.length">{{ saving ? $t("common.saving") : $t("sales.create") }}</button></div>
      </div>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>
    <div class="panel">
      <h3>{{ $t("sales.invoices") }}</h3>
      <p v-if="!rows.length" class="empty">{{ $t("sales.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>#</th><th>{{ $t("sales.customer") }}</th><th>{{ $t("common.total") }}</th><th>{{ $t("common.paid") }}</th>
            <th>{{ $t("common.outstanding") }}</th><th>{{ $t("common.status") }}</th><th>{{ $t("common.actions") }}</th>
          </tr></thead>
          <tbody>
            <tr v-for="inv in rows" :key="inv.id">
              <td>{{ inv.id }}</td><td>{{ inv.customer_name || $t("common.walkin") }}</td>
              <td>{{ inv.total }}</td><td>{{ inv.paid }}</td><td>{{ inv.outstanding }}</td>
              <td><span class="badge">{{ $t("common." + inv.status) }}</span></td>
              <td>
                <button v-if="inv.status === 'draft'" class="btn ghost" @click="act(inv, 'post')">{{ $t("common.post") }}</button>
                <button v-if="inv.status === 'draft'" class="btn ghost" @click="act(inv, 'cancel')">{{ $t("common.cancel") }}</button>
                <button v-if="inv.status === 'posted' && Number(inv.outstanding) > 0" class="btn ghost" @click="pay(inv)">{{ $t("sales.payment") }}</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const { t } = useI18n();
const rows = ref<any[]>([]);
const customers = ref<any[]>([]);
const customer = ref<number | null>(null);
const barcode = ref("");
const items = ref<any[]>([]);
const saving = ref(false);
const flash = ref("");
const scanError = ref("");
const total = computed(() => items.value.reduce((s, it) => s + it.quantity * it.unit_price, 0));
async function load() { const d = await request("/sales-invoices"); rows.value = d.results ?? d; }
async function addByBarcode() {
  scanError.value = "";
  const code = barcode.value.trim();
  if (!code) return;
  try {
    const p = await request(`/products/lookup/?barcode=${encodeURIComponent(code)}`);
    const existing = items.value.find((i) => i.product === p.id);
    if (existing) existing.quantity += 1;
    else items.value.push({ product: p.id, product_name: p.name, quantity: 1, unit_price: p.sale_price });
    barcode.value = "";
  } catch { scanError.value = t("sales.not_found"); }
}
async function create() {
  saving.value = true; flash.value = "";
  try {
    await request("/sales-invoices", {
      method: "POST",
      body: JSON.stringify({ customer: customer.value, items: items.value.map(({ product, quantity, unit_price }) => ({ product, quantity, unit_price })) }),
    });
    items.value = []; await load();
  } catch { flash.value = t("common.error"); } finally { saving.value = false; }
}
async function act(inv: any, action: string) {
  try { await request(`/sales-invoices/${inv.id}/${action}/`, { method: "POST" }); await load(); }
  catch (e: any) { flash.value = e.message || t("common.error"); }
}
async function pay(inv: any) {
  const amount = prompt(`${t("sales.payment")} #${inv.id} (${t("common.outstanding")}: ${inv.outstanding})`, String(inv.outstanding));
  if (!amount) return;
  try {
    await request("/customer-payments", { method: "POST", body: JSON.stringify({ invoice: inv.id, amount, method: "cash" }) });
    await load();
  } catch (e: any) { flash.value = e.message || t("common.error"); }
}
onMounted(async () => {
  const c = await request("/customers");
  customers.value = c.results ?? c;
  await load();
});
</script>

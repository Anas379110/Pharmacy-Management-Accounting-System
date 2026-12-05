<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("purchases.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("purchases.new") }}</h3>
      <div class="form-row">
        <label class="field"><span>{{ $t("purchases.supplier") }}</span>
          <select v-model="supplier"><option v-for="s in suppliers" :key="s.id" :value="s.id">{{ s.name }}</option></select>
        </label>
        <label class="field"><span>{{ $t("purchases.product") }}</span>
          <select v-model="draftItem.product"><option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option></select>
        </label>
        <label class="field"><span>{{ $t("purchases.batch") }}</span><input v-model="draftItem.batch_number" /></label>
        <label class="field"><span>{{ $t("purchases.expiry") }}</span><input v-model="draftItem.expiry_date" type="date" /></label>
        <label class="field"><span>{{ $t("purchases.qty") }}</span><input v-model.number="draftItem.quantity" type="number" min="1" /></label>
        <label class="field"><span>{{ $t("purchases.cost") }}</span><input v-model="draftItem.unit_cost" type="number" step="0.01" min="0" /></label>
        <div class="form-actions"><button class="btn ghost" @click="addItem">{{ $t("purchases.add_item") }}</button></div>
      </div>
      <div class="table-wrap" v-if="items.length">
        <table>
          <thead><tr><th>{{ $t("purchases.product") }}</th><th>{{ $t("purchases.batch") }}</th><th>{{ $t("purchases.expiry") }}</th><th>{{ $t("purchases.qty") }}</th><th>{{ $t("purchases.cost") }}</th><th></th></tr></thead>
          <tbody>
            <tr v-for="(it, i) in items" :key="i">
              <td>{{ productName(it.product) }}</td><td>{{ it.batch_number }}</td><td>{{ it.expiry_date }}</td>
              <td>{{ it.quantity }}</td><td>{{ it.unit_cost }}</td>
              <td><button class="btn ghost" @click="items.splice(i, 1)">{{ $t("purchases.remove") }}</button></td>
            </tr>
          </tbody>
        </table>
        <div class="form-actions"><button class="btn" @click="create" :disabled="saving || !items.length || !supplier">{{ saving ? $t("common.saving") : $t("purchases.create") }}</button></div>
      </div>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>
    <div class="panel">
      <h3>{{ $t("purchases.invoices") }}</h3>
      <p v-if="!rows.length" class="empty">{{ $t("purchases.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>#</th><th>{{ $t("purchases.supplier") }}</th><th>{{ $t("common.total") }}</th><th>{{ $t("common.paid") }}</th>
            <th>{{ $t("common.outstanding") }}</th><th>{{ $t("common.status") }}</th><th>{{ $t("common.actions") }}</th>
          </tr></thead>
          <tbody>
            <tr v-for="inv in rows" :key="inv.id">
              <td>{{ inv.id }}</td><td>{{ inv.supplier_name }}</td>
              <td>{{ inv.total }}</td><td>{{ inv.paid }}</td><td>{{ inv.outstanding }}</td>
              <td><span class="badge">{{ $t("common." + inv.status) }}</span></td>
              <td>
                <button v-if="inv.status === 'draft'" class="btn ghost" @click="act(inv, 'post')">{{ $t("common.post") }}</button>
                <button v-if="inv.status === 'draft'" class="btn ghost" @click="act(inv, 'cancel')">{{ $t("common.cancel") }}</button>
                <button v-if="inv.status === 'posted' && Number(inv.outstanding) > 0" class="btn ghost" @click="pay(inv)">{{ $t("purchases.payment") }}</button>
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
const suppliers = ref<any[]>([]);
const products = ref<any[]>([]);
const supplier = ref<number | null>(null);
const items = ref<any[]>([]);
const saving = ref(false);
const flash = ref("");
const draftItem = reactive({ product: null as number | null, batch_number: "", expiry_date: "", quantity: 1, unit_cost: "" });
function productName(id: number) { return products.value.find((p) => p.id === id)?.name ?? id; }
async function load() { const d = await request("/purchase-invoices"); rows.value = d.results ?? d; }
function addItem() {
  if (!draftItem.product || !draftItem.batch_number || !draftItem.expiry_date || !draftItem.unit_cost) return;
  items.value.push({ ...draftItem });
  draftItem.batch_number = ""; draftItem.expiry_date = ""; draftItem.quantity = 1; draftItem.unit_cost = "";
}
async function create() {
  saving.value = true; flash.value = "";
  try {
    await request("/purchase-invoices", { method: "POST", body: JSON.stringify({ supplier: supplier.value, items: items.value }) });
    items.value = []; await load();
  } catch { flash.value = t("common.error"); } finally { saving.value = false; }
}
async function act(inv: any, action: string) {
  try { await request(`/purchase-invoices/${inv.id}/${action}/`, { method: "POST" }); await load(); }
  catch (e: any) { flash.value = e.message || t("common.error"); }
}
async function pay(inv: any) {
  const amount = prompt(`${t("purchases.payment")} #${inv.id} (${t("common.outstanding")}: ${inv.outstanding})`, String(inv.outstanding));
  if (!amount) return;
  try {
    await request("/supplier-payments", { method: "POST", body: JSON.stringify({ invoice: inv.id, amount, method: "transfer" }) });
    await load();
  } catch (e: any) { flash.value = e.message || t("common.error"); }
}
onMounted(async () => {
  const [s, p] = await Promise.all([request("/suppliers"), request("/products")]);
  suppliers.value = s.results ?? s; products.value = p.results ?? p;
  supplier.value = suppliers.value[0]?.id ?? null;
  draftItem.product = products.value[0]?.id ?? null;
  await load();
});
</script>

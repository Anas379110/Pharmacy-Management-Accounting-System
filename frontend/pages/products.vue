<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("products.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("products.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field"><span>{{ $t("products.name") }}</span><input v-model="form.name" required /></label>
          <label class="field"><span>{{ $t("products.barcode") }}</span><input v-model="form.barcode" required /></label>
          <label class="field"><span>{{ $t("products.unit") }}</span><input v-model="form.unit" /></label>
        </div>
        <div class="form-row">
          <label class="field"><span>{{ $t("products.sale_price") }}</span><input v-model="form.sale_price" type="number" step="0.01" min="0" required /></label>
          <label class="field"><span>{{ $t("products.purchase_price") }}</span><input v-model="form.purchase_price" type="number" step="0.01" min="0" required /></label>
          <label class="field"><span>{{ $t("products.min_stock") }}</span><input v-model.number="form.min_stock" type="number" min="0" /></label>
          <div class="form-actions"><button class="btn" type="submit" :disabled="saving">{{ saving ? $t("common.saving") : $t("common.save") }}</button></div>
        </div>
      </form>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>
    <div class="toolbar"><input v-model="search" :placeholder="$t('products.search')" /></div>
    <div class="panel">
      <p v-if="!filtered.length" class="empty">{{ $t("products.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>{{ $t("products.name") }}</th><th>{{ $t("products.barcode") }}</th><th>{{ $t("products.unit") }}</th>
            <th>{{ $t("products.sale_price") }}</th><th>{{ $t("products.purchase_price") }}</th><th>{{ $t("products.stock") }}</th>
          </tr></thead>
          <tbody>
            <tr v-for="p in filtered" :key="p.id">
              <td>{{ p.name }}</td><td>{{ p.barcode }}</td><td>{{ p.unit }}</td>
              <td>{{ p.sale_price }}</td><td>{{ p.purchase_price }}</td>
              <td>{{ p.stock }} <span v-if="p.stock < p.min_stock" class="badge warn">{{ $t("products.low") }}</span></td>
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
const search = ref("");
const saving = ref(false);
const flash = ref("");
const form = reactive({ name: "", barcode: "", unit: "box", sale_price: "", purchase_price: "", min_stock: 0 });
const filtered = computed(() => {
  const q = search.value.trim().toLowerCase();
  if (!q) return rows.value;
  return rows.value.filter((p) => p.name.toLowerCase().includes(q) || p.barcode.includes(q));
});
async function load() { const d = await request("/products"); rows.value = d.results ?? d; }
async function save() {
  saving.value = true; flash.value = "";
  try {
    await request("/products", { method: "POST", body: JSON.stringify(form) });
    form.name = ""; form.barcode = ""; form.sale_price = ""; form.purchase_price = ""; form.min_stock = 0;
    await load();
  } catch { flash.value = t("common.error"); } finally { saving.value = false; }
}
onMounted(load);
</script>

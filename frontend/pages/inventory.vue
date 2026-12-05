<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("inventory.title") }}</h2></div>
    <div class="toolbar">
      <select v-model="mode" @change="load">
        <option value="all">{{ $t("inventory.all") }}</option>
        <option value="near">{{ $t("inventory.near") }}</option>
        <option value="expired">{{ $t("inventory.expired") }}</option>
      </select>
    </div>
    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("inventory.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>{{ $t("inventory.product") }}</th><th>{{ $t("inventory.batch") }}</th><th>{{ $t("inventory.expiry") }}</th>
            <th>{{ $t("inventory.quantity") }}</th><th>{{ $t("inventory.received") }}</th><th>{{ $t("common.status") }}</th>
          </tr></thead>
          <tbody>
            <tr v-for="b in rows" :key="b.id">
              <td>{{ b.product_name }}</td><td>{{ b.batch_number }}</td><td>{{ b.expiry_date }}</td>
              <td>{{ b.quantity }}</td><td>{{ b.received_at?.slice(0, 10) }}</td>
              <td><span class="badge" :class="{ warn: b.is_expired }">{{ b.is_expired ? $t("inventory.state_expired") : $t("inventory.state_ok") }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const rows = ref<any[]>([]);
const mode = ref("all");
async function load() {
  const path = mode.value === "all" ? "/batches" : mode.value === "near" ? "/batches/near-expiry/?days=90" : "/batches/expired/";
  const d = await request(path);
  rows.value = d.results ?? d;
}
onMounted(load);
</script>

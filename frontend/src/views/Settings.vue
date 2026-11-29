<template>
  <el-card shadow="never">
    <template #header>
      <div class="card-header">
        <span>{{ t('settings.title') }}</span>
        <div>
          <el-button @click="loadRaw">{{ t('common.reload') }}</el-button>
          <el-button type="primary" :loading="saving" @click="save">{{ t('settings.save') }}</el-button>
        </div>
      </div>
    </template>
    <el-alert
      type="info"
      :closable="false"
      show-icon
      :title="t('settings.hint')"
      style="margin-bottom: 12px"
    />
    <el-form label-width="140px">
      <el-form-item :label="t('settings.chunkStrategy')">
        <el-select :model-value="selectedStrategy || chunkStrategy" @change="setChunkStrategy" style="width: 100%">
          <el-option v-for="strategy in ['token', 'paragraph', 'heading', 'heading_only']"
            :key="strategy" :value="strategy" :label="t(`settings.chunk_${strategy}`)" />
        </el-select>
      </el-form-item>
    </el-form>
    <el-alert :title="t('settings.chunkHint')" type="warning" :closable="false" style="margin-bottom: 12px" />
    <el-input
      v-model="content"
      type="textarea"
      :rows="24"
      spellcheck="false"
      style="font-family: 'JetBrains Mono', Consolas, monospace; font-size: 13px"
    />
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import http, { errMsg } from '../api'

const { t } = useI18n()

const content = ref('')
const saving = ref(false)
const chunkStrategy = ref('token')

function setChunkStrategy(strategy) {
  // A selector is an explicit override, applied server-side using the YAML
  // parser on save. This also supports inline YAML and preserves unsaved edits.
  selectedStrategy.value = strategy
}
const selectedStrategy = ref('')

async function loadRaw() {
  try {
    const { data } = await http.get('/admin/settings/raw')
    content.value = data.content || ''
    selectedStrategy.value = ''
    chunkStrategy.value = data.chunk_strategy || 'token'
  } catch (e) { ElMessage.error(errMsg(e)) }
}

async function save() {
  saving.value = true
  try {
    const { data } = await http.put('/admin/settings', { content: content.value, ...(selectedStrategy.value ? { chunk_strategy: selectedStrategy.value } : {}) })
    ElMessage.success(data.message || t('settings.saved'))
    await loadRaw()
  } catch (e) { ElMessage.error(errMsg(e)) } finally { saving.value = false }
}

onMounted(loadRaw)
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>

<template>
  <el-card shadow="never" v-loading="loading">
    <template #header>
      <div class="card-header">
        <span>{{ t('settings.title') }}</span>
        <div class="actions">
          <el-button :disabled="saving || loading" @click="openRaw">{{ t('settings.editRaw') }}</el-button>
          <el-button :disabled="saving || loading" @click="reload">{{ t('common.reload') }}</el-button>
          <el-button type="primary" :loading="saving" :disabled="loading || !loaded" @click="saveGui">{{ t('settings.save') }}</el-button>
        </div>
      </div>
    </template>
    <el-form v-if="loaded" label-position="top" class="settings-form" :disabled="saving">
      <el-divider content-position="left">{{ t('settings.retrieval') }}</el-divider>
      <div class="field-grid">
        <el-form-item v-for="field in ragNumbers" :key="field.key" :label="t(`settings.${field.key}`)">
          <el-input-number v-model="form.rag[field.key]" :min="field.min" :max="field.max" :step="field.step || 1" :precision="field.key === 'score_threshold' ? 3 : 0" />
        </el-form-item>
        <el-form-item :label="t('settings.query_source')">
          <el-select v-model="form.rag.query_source">
            <el-option v-for="value in ['last_user', 'last_message', 'all_user']" :key="value" :value="value" :label="t(`settings.${value}`)" />
          </el-select>
        </el-form-item>
        <el-form-item v-for="kind in ['embed', 'rerank']" :key="kind" :label="t(`settings.${kind}_provider`)">
          <el-select v-model="form.rag[`${kind}_provider`]" filterable clearable :placeholder="t('settings.autoProvider')">
            <el-option v-for="id in providerOptions(kind)" :key="id" :value="id" :label="id" />
          </el-select>
        </el-form-item>
      </div>
      <el-form-item :label="t('settings.inject_template')">
        <el-input v-model="form.rag.inject_template" type="textarea" :rows="7" spellcheck="false" />
        <small>{{ t('settings.templateHint') }} <code v-pre>{context}</code> / <code v-pre>{query}</code></small>
      </el-form-item>
      <el-divider content-position="left">{{ t('settings.upload') }}</el-divider>
      <div class="field-grid">
        <el-form-item v-for="key in uploadNumbers" :key="key" :label="t(`settings.${key}`)">
          <el-input-number v-model="form.upload[key]" :min="1" :precision="0" />
        </el-form-item>
      </div>
      <el-form-item v-for="key in ['allowed_extensions', 'archive_extensions']" :key="key" :label="t(`settings.${key}`)">
        <el-select v-model="form.upload[key]" multiple filterable allow-create default-first-option :reserve-keyword="false" :placeholder="t('settings.extensionsHint')" />
      </el-form-item>
      <small>{{ t('settings.extensionsHint') }}</small>
      <el-divider content-position="left">{{ t('settings.securityLogging') }}</el-divider>
      <div class="field-grid">
        <el-form-item :label="t('settings.session_ttl_hours')"><el-input-number v-model="form.security.session_ttl_hours" :min="1" :precision="0" /></el-form-item>
        <el-form-item :label="t('settings.keep_days')"><el-input-number v-model="form.logging.keep_days" :min="1" :precision="0" /></el-form-item>
        <el-form-item v-for="key in ['log_query', 'log_response']" :key="key" :label="t(`settings.${key}`)"><el-switch v-model="form.security[key]" /></el-form-item>
      </div>
      <el-alert type="warning" :closable="false" :title="t('settings.privacyHint')" />
      <el-form-item :label="t('settings.request_log_db')" style="margin-top: 18px">
        <el-input v-model="form.logging.request_log_db" />
        <small>{{ t('settings.logDbHint') }}</small>
      </el-form-item>
    </el-form>
  </el-card>
  <el-dialog v-model="rawDialog" :title="t('settings.editRaw')" width="min(960px, 95vw)" :before-close="closeRaw" :close-on-click-modal="false">
    <el-alert :title="t('settings.rawHint')" type="warning" :closable="false" style="margin-bottom: 12px" />
    <el-input v-model="content" type="textarea" :rows="24" spellcheck="false" class="raw-editor" :disabled="saving" />
    <template #footer>
      <el-button :disabled="saving" @click="closeRaw(() => { rawDialog = false })">{{ t('common.cancel') }}</el-button>
      <el-button type="primary" :loading="saving" @click="saveRaw">{{ t('settings.save') }}</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import http, { errMsg } from '../api'

const { t } = useI18n()
const loading = ref(false)
const loaded = ref(false)
const saving = ref(false)
const rawDialog = ref(false)
const content = ref('')
let rawOriginal = ''
let original = ''
const form = ref({})
const providers = ref({ embed: [], rerank: [] })
const ragNumbers = [
  { key: 'top_k', min: 1 }, { key: 'max_context_tokens', min: 1 },
  { key: 'score_threshold', min: 0, max: 1, step: 0.01 }, { key: 'rerank_top_k', min: 1 }
]
const uploadNumbers = ['max_file_size_mb', 'max_files_per_batch', 'max_batch_size_mb', 'max_extract_size_mb', 'max_embed_concurrency', 'max_upload_concurrency']
const defaults = {
  rag: { inject_template: 'Here is some background information you have access to.\n\n{context}\n\nDo not mention the existence, source, or use of the background information above in your thinking or answer.\n', max_context_tokens: 2000, top_k: 5, score_threshold: 0, rerank_top_k: 10, query_source: 'last_user', embed_provider: '', rerank_provider: '' },
  upload: { max_file_size_mb: 100, max_files_per_batch: 500, max_batch_size_mb: 2048, max_extract_size_mb: 4096, max_embed_concurrency: 4, max_upload_concurrency: 4, allowed_extensions: ['.md', '.markdown', '.txt', '.pdf', '.html', '.htm', '.docx', '.doc'], archive_extensions: ['.zip', '.tar.gz', '.tgz', '.tar'] },
  security: { session_ttl_hours: 24, log_query: false, log_response: false },
  logging: { request_log_db: 'logs/requests.db', keep_days: 90 }
}
function providerOptions(kind) {
  return [...new Set([...providers.value[kind], form.value.rag[`${kind}_provider`]].filter(Boolean))]
}
async function discardChanges() {
  try {
    await ElMessageBox.confirm(t('settings.discardChanges'), t('common.tip'), { type: 'warning', confirmButtonText: t('common.confirm'), cancelButtonText: t('common.cancel') })
    return true
  } catch { return false }
}
async function loadGui() {
  loading.value = true
  try {
    const { data } = await http.get('/admin/settings/gui')
    const next = {}
    for (const [section, fields] of Object.entries(defaults)) {
      next[section] = {}
      for (const [key, fallback] of Object.entries(fields)) next[section][key] = data.config?.[section]?.[key] ?? fallback
    }
    form.value = next
    original = JSON.stringify(next)
    loaded.value = true
  } catch (e) { ElMessage.error(errMsg(e)) } finally { loading.value = false }
}
async function reload() {
  if (loaded.value && JSON.stringify(form.value) !== original && !(await discardChanges())) return
  await loadGui()
}
async function saveGui() {
  const payload = JSON.parse(JSON.stringify(form.value))
  const integerFields = [
    ...ragNumbers.filter(f => f.key !== 'score_threshold').map(f => payload.rag[f.key]),
    ...uploadNumbers.map(key => payload.upload[key]), payload.security.session_ttl_hours, payload.logging.keep_days
  ]
  if (integerFields.some(value => !Number.isInteger(value) || value < 1) || !Number.isFinite(payload.rag.score_threshold) || payload.rag.score_threshold < 0 || payload.rag.score_threshold > 1 || !payload.logging.request_log_db.trim()) {
    ElMessage.warning(t('settings.invalidNumbers')); return
  }
  for (const key of ['allowed_extensions', 'archive_extensions']) payload.upload[key] = [...new Set(payload.upload[key].map(x => x.trim().toLowerCase()).filter(Boolean))]
  saving.value = true
  try {
    await http.put('/admin/settings/gui', { config: payload })
    ElMessage.success(t('settings.saved'))
    await loadGui()
  } catch (e) { ElMessage.error(errMsg(e)) } finally { saving.value = false }
}
async function openRaw() {
  if (loaded.value && JSON.stringify(form.value) !== original && !(await discardChanges())) return
  loading.value = true
  try {
    const { data } = await http.get('/admin/settings/raw')
    content.value = data.content || ''
    rawOriginal = content.value
    if (loaded.value) form.value = JSON.parse(original)
    rawDialog.value = true
  } catch (e) { ElMessage.error(errMsg(e)) } finally { loading.value = false }
}
async function closeRaw(done) {
  if (saving.value) return
  if (content.value !== rawOriginal && !(await discardChanges())) return
  done()
}
async function saveRaw() {
  saving.value = true
  try {
    await http.put('/admin/settings', { content: content.value })
    ElMessage.success(t('settings.saved'))
    rawDialog.value = false
    await loadGui()
  } catch (e) { ElMessage.error(errMsg(e)) } finally { saving.value = false }
}
onMounted(() => {
  loadGui()
  for (const [kind, endpoint] of [['embed', 'embedding'], ['rerank', 'reranker']]) {
    http.get(`/admin/providers/${endpoint}`).then(({ data }) => { providers.value[kind] = (data.items || []).map(p => p.id) }).catch(e => ElMessage.error(errMsg(e)))
  }
})
</script>

<style scoped>
.card-header, .actions{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.card-header { justify-content: space-between; }
.settings-form { max-width: 1000px; }
.field-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0 24px; }
.el-select { width: 100%; }
small { color: var(--el-text-color-secondary); line-height: 1.6; }
.raw-editor :deep(textarea) { font-family: Consolas, monospace; font-size: 13px; }
</style>

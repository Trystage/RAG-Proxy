import assert from 'node:assert/strict'
import { readFile, readdir } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { createI18n } from 'vue-i18n'

const root = new URL('../src/', import.meta.url)
const locales = ['zh', 'en', 'ru', 'es', 'pt']
const messages = {}
const flatten = (object, prefix = '') => Object.fromEntries(Object.entries(object).flatMap(([key, value]) => {
  const path = prefix ? `${prefix}.${key}` : key
  return typeof value === 'object' ? Object.entries(flatten(value, path)) : [[path, value]]
}))
for (const locale of locales) {
  const source = await readFile(new URL(`i18n/${locale}.js`, root), 'utf8')
  messages[locale] = (await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}`)).default
}
const baseline = flatten(messages.en)
const keys = Object.keys(baseline).sort()
const params = value => [...value.matchAll(/\{(\w+)\}/g)].map(match => match[1]).sort()
for (const locale of locales) {
  const entries = flatten(messages[locale])
  assert.deepEqual(Object.keys(entries).sort(), keys, `${locale}: missing or unexpected keys`)
  const i18n = createI18n({ legacy: false, locale, fallbackLocale: false, messages: { [locale]: messages[locale] }, missingWarn: false, fallbackWarn: false })
  for (const [key, value] of Object.entries(entries)) {
    assert.equal(typeof value, 'string', `${locale}.${key}: expected string`)
    assert.ok(value.trim(), `${locale}.${key}: empty translation`)
    assert.deepEqual(params(value), params(baseline[key]), `${locale}.${key}: interpolation mismatch`)
    const errors = []
    i18n.global.t(key, Object.fromEntries(params(value).map(name => [name, 'TEST'])), { onError: error => errors.push(error.message) })
    assert.deepEqual(errors, [], `${locale}.${key}: invalid message syntax`)
  }
  console.log(`${locale}: ${keys.length} keys, placeholders and message syntax OK`)
}
async function checkViews(directory) {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const url = new URL(entry.name + (entry.isDirectory() ? '/' : ''), directory)
    if (entry.isDirectory()) await checkViews(url)
    else if (/\.(vue|js)$/.test(entry.name) && !fileURLToPath(url).includes(`${process.platform === 'win32' ? '\\' : '/'}i18n${process.platform === 'win32' ? '\\' : '/'}`)) {
      const source = await readFile(url, 'utf8')
      for (const match of source.matchAll(/\b(?:t|tr)\(\s*['"]([\w.]+)['"]/g)) {
        assert.ok(match[1] in baseline, `${fileURLToPath(url)}: undefined translation ${match[1]}`)
      }
    }
  }
}
await checkViews(root)
console.log('Static UI translation references OK')

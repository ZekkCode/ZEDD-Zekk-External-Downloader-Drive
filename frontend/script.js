/* ZEDD page: talks to the local server that served it (same address). */

const TEXT = {
    id: {
        login: 'Login dengan Google', logout: 'Keluar',
        title1: 'Unduh Apa Saja', title2: 'ke Drive atau Komputer.',
        subtitle: 'YouTube, TikTok, Instagram, tautan langsung, dan ratusan sumber lainnya',
        urlPlaceholder: 'Tempel tautan di sini', download: 'Unduh & Simpan',
        kind: 'Jenis', kindVideo: 'Video, kualitas terbaik', kindAudio: 'Audio saja (MP3)',
        target: 'Simpan ke', targetLocal: 'Komputer ini', folder: 'Folder di Drive',
        hintLocal: 'Disimpan di {dir}', hintDrive: 'Folder dibuat otomatis bila belum ada.',
        openDrive: 'Buka di Google Drive', more: '+1000 lainnya',
        setupTitle: 'Mau simpan langsung ke Google Drive?',
        setupDesc: 'Opsional. Tanpa langkah ini, hasil unduhan disimpan di komputer.',
        step1: 'Buat proyek Google Cloud', step2: 'Aktifkan Google Drive API',
        step3: 'Buat OAuth Client ID jenis "Web application" dengan Redirect URI:',
        step4: 'Isi Client ID dan Secret di backend/.env, lalu jalankan ulang ZEDD.',
        open: 'Buka', footer: 'sumber terbuka dengan lisensi MIT. Didukung yt-dlp.',
        queued: 'Menunggu giliran...', downloading: 'Mengunduh...', uploading: 'Mengunggah ke Google Drive...',
        done: 'Selesai', error: 'Gagal', savedTo: 'Tersimpan di {path}',
        needUrl: 'Tempel tautan yang lengkap dulu, diawali https://',
        needLogin: 'Login dengan Google dulu.', popup: 'Izinkan jendela pop-up untuk login.',
        offline: 'ZEDD tidak merespons. Pastikan jendela ZEDD masih terbuka.',
        welcome: 'Login berhasil. Unduhan bisa disimpan ke Drive.',
    },
    en: {
        login: 'Sign in with Google', logout: 'Sign out',
        title1: 'Download anything', title2: 'to Drive or disk.',
        subtitle: 'YouTube, TikTok, Instagram, direct links, and hundreds of other sources',
        urlPlaceholder: 'Paste a link here', download: 'Download & save',
        kind: 'Type', kindVideo: 'Video, best quality', kindAudio: 'Audio only (MP3)',
        target: 'Save to', targetLocal: 'This computer', folder: 'Drive folder',
        hintLocal: 'Saved in {dir}', hintDrive: 'The folder is created if it does not exist.',
        openDrive: 'Open in Google Drive', more: '1000+ more',
        setupTitle: 'Want to save straight to Google Drive?',
        setupDesc: 'Optional. Without these steps, downloads are saved on this computer.',
        step1: 'Create a Google Cloud project', step2: 'Enable the Google Drive API',
        step3: 'Create an OAuth client ID of type "Web application" with this redirect URI:',
        step4: 'Put the client ID and secret in backend/.env, then restart ZEDD.',
        open: 'Open', footer: 'open source under the MIT License. Powered by yt-dlp.',
        queued: 'Waiting for a free slot...', downloading: 'Downloading...', uploading: 'Uploading to Google Drive...',
        done: 'Done', error: 'Failed', savedTo: 'Saved to {path}',
        needUrl: 'Paste a full link first, starting with https://',
        needLogin: 'Sign in with Google first.', popup: 'Allow pop-ups to sign in.',
        offline: 'ZEDD is not responding. Check that its window is still open.',
        welcome: 'Signed in. Downloads can now go to Drive.',
    },
};

const $ = (id) => document.getElementById(id);
const track = document.querySelector('.progress-track');

let lang = localStorage.getItem('zedd_lang') || (navigator.language.startsWith('id') ? 'id' : 'en');
let config = { drive_enabled: false, download_dir: '' };
let lastJob = null;
let loginTimer = null;

function t(key, values = {}) {
    return TEXT[lang][key].replace(/\{(\w+)\}/g, (_, name) => values[name] ?? '');
}

const show = (element, visible) => element.classList.toggle('hidden', !visible);

async function api(path, options) {
    let response;
    try {
        response = await fetch(path, options);
    } catch {
        throw new Error(t('offline'));
    }
    const data = await response.json().catch(() => ({}));
    if (response.status === 401) throw new Error(t('needLogin'));
    if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : t('needUrl'));
    return data;
}

// Language

function applyLanguage() {
    document.documentElement.lang = lang;
    document.querySelectorAll('[data-i18n]').forEach((el) => { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => { el.placeholder = t(el.dataset.i18nPlaceholder); });
    $('lang-btn').textContent = lang === 'id' ? 'EN' : 'ID';
    $('lang-btn').setAttribute('aria-label', lang === 'id' ? 'Switch to English' : 'Ganti ke bahasa Indonesia');
    renderTarget();
    if (lastJob) renderJob(lastJob);
}

// Google account

function renderAccount(account) {
    show($('login-btn'), config.drive_enabled && !account.logged_in);
    show($('user-profile'), account.logged_in);
    $('user-name').textContent = account.name || '';
    show($('user-avatar'), Boolean(account.avatar));
    if (account.avatar) $('user-avatar').src = account.avatar;

    const drive = $('target-select').querySelector('[value=drive]');
    drive.disabled = !account.logged_in;
    $('target-select').value = account.logged_in ? 'drive' : 'local';
    renderTarget();
}

function renderTarget() {
    const toDrive = $('target-select').value === 'drive';
    show($('folder-option'), toDrive);
    $('target-hint').textContent = toDrive ? t('hintDrive') : t('hintLocal', { dir: config.download_dir });
}

async function login() {
    try {
        const { auth_url } = await api('/auth/login');
        if (!window.open(auth_url, 'zedd_auth', 'width=520,height=680')) {
            toast(t('popup'), 'warning');
            return;
        }
    } catch (error) {
        toast(error.message, 'error');
        return;
    }
    // Google's pages cut the link to this window, so ask the server instead.
    clearInterval(loginTimer);
    const giveUp = Date.now() + 5 * 60 * 1000;
    loginTimer = setInterval(async () => {
        const account = await api('/auth/me').catch(() => ({ logged_in: false }));
        if (account.logged_in) {
            renderAccount(account);
            toast(t('welcome'), 'success');
        }
        if (account.logged_in || Date.now() > giveUp) clearInterval(loginTimer);
    }, 1500);
}

async function logout() {
    try {
        renderAccount(await api('/auth/logout', { method: 'POST' }));
    } catch (error) {
        toast(error.message, 'error');
    }
}

// Downloads

function setBusy(busy) {
    $('download-btn').disabled = busy;
    show(document.querySelector('.btn-text'), !busy);
    show(document.querySelector('.btn-spinner'), busy);
}

function renderJob(job) {
    lastJob = job;
    const finished = job.status === 'done';
    const failed = job.status === 'error';
    show($('status-area'), true);
    $('status-area').classList.toggle('status-success', finished);
    $('status-area').classList.toggle('status-error', failed);
    $('progress-bar').classList.toggle('bar-success', finished);
    $('progress-bar').classList.toggle('bar-error', failed);

    $('status-icon').textContent = finished ? '✅' : failed ? '❌' : '⏳';
    $('status-text').textContent = t(job.status);
    $('status-sub').textContent = failed ? job.error
        : job.saved_to ? t('savedTo', { path: job.saved_to }) : job.file_name;
    $('progress-bar').style.width = `${job.progress}%`;
    $('progress-percent').textContent = `${job.progress}%`;
    track.setAttribute('aria-valuenow', job.progress);

    show($('result-link-area'), Boolean(job.drive_link));
    if (job.drive_link) $('result-link').href = job.drive_link;
}

function follow(jobId) {
    return new Promise((resolve, reject) => {
        const events = new EventSource(`/download/status/${jobId}`);
        events.onmessage = ({ data }) => {
            const job = JSON.parse(data);
            renderJob(job);
            if (job.status === 'done' || job.status === 'error') {
                events.close();
                resolve();
            }
        };
        events.onerror = () => {
            events.close();
            reject(new Error(t('offline')));
        };
    });
}

async function startDownload() {
    const url = $('url-input').value.trim();
    if (!/^https?:\/\/\S+$/i.test(url)) {
        toast(t('needUrl'), 'warning');
        $('url-input').focus();
        return;
    }
    setBusy(true);
    try {
        renderJob({ status: 'queued', progress: 0, file_name: '' });
        const { job_id } = await api('/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url,
                kind: $('kind-select').value,
                target: $('target-select').value,
                folder: $('folder-input').value,
            }),
        });
        await follow(job_id);
    } catch (error) {
        renderJob({ status: 'error', progress: 0, error: error.message });
    } finally {
        setBusy(false);
    }
}

function toast(message, type = 'info') {
    document.querySelectorAll('.toast').forEach((el) => el.remove());
    const el = document.createElement('div');
    el.className = `toast toast-${type}`;
    el.setAttribute('role', 'status');
    el.textContent = message;
    document.body.appendChild(el);
    requestAnimationFrame(() => el.classList.add('toast-visible'));
    setTimeout(() => el.remove(), 4400);
}

// Start

$('lang-btn').addEventListener('click', () => {
    lang = lang === 'id' ? 'en' : 'id';
    localStorage.setItem('zedd_lang', lang);
    applyLanguage();
});
$('login-btn').addEventListener('click', login);
$('logout-btn').addEventListener('click', logout);
$('target-select').addEventListener('change', renderTarget);
$('download-btn').addEventListener('click', startDownload);
$('url-input').addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !$('download-btn').disabled) startDownload();
});
$('setup-dismiss-btn').addEventListener('click', () => {
    show($('setup-panel'), false);
    localStorage.setItem('zedd_setup_dismissed', '1');
});

(async () => {
    applyLanguage();
    try {
        config = await api('/config');
        renderAccount(await api('/auth/me'));
        show($('setup-panel'), !config.drive_enabled && !localStorage.getItem('zedd_setup_dismissed'));
        $('redirect-uri').textContent = `${location.origin}/auth/callback`;
    } catch (error) {
        toast(error.message, 'error');
    }
})();

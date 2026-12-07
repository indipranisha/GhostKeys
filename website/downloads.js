const repository = 'indipranisha/GhostKeys';
const releasesUrl = `https://github.com/${repository}/releases`;
const endpoint = `https://api.github.com/repos/${repository}/releases/latest`;
const fallbackVersion = document.querySelector('#download').dataset.fallbackVersion;
const picker = document.querySelector('.download-picker');
const role = document.querySelector('#download-role');
const platform = document.querySelector('#download-platform');
const button = document.querySelector('#selected-download');
const alternatives = document.querySelector('.download-alternatives');
const releasePage = document.querySelector('#release-page');
const checksums = document.querySelector('#release-checksums');
const status = document.querySelector('#release-status');

const packages = new Map(Array.from(alternatives.querySelectorAll('[data-download]'), link => {
  const filename = new URL(link.href).pathname.split('/').pop();
  return [link.dataset.download, {
    link,
    filenameSuffix: filename.slice(`GhostKeys-${fallbackVersion}`.length),
    label: link.textContent,
    accessibleLabel: link.getAttribute('aria-label')
  }];
}));

function updateDownload() {
  const { link, label } = packages.get(`${role.value}-${platform.value}`);
  const roleName = role.selectedOptions[0].textContent;
  const platformName = platform.selectedOptions[0].textContent;
  const available = link.hasAttribute('href');

  button.href = available ? link.href : releasePage.href;
  button.textContent = available
    ? `Download ${roleName} for ${platformName} (${label})`
    : 'See available packages on GitHub';
  button.setAttribute('aria-describedby', available ? 'download-note' : 'download-availability');
  document.querySelector('#download-availability').textContent = available
    ? ''
    : `No ${roleName} package for ${platformName} is attached to this release.`;
}

let verifiedVersion;

async function refreshRelease() {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 5000);
  try {
    const response = await fetch(endpoint, {
      cache: 'no-cache',
      signal: controller.signal
    });
    if (!response.ok) throw new Error('GitHub release request failed');
    const release = await response.json();
    const tag = release.tag_name;
    if (release.draft !== false || release.prerelease !== false ||
        typeof tag !== 'string' || !/^v?\d+\.\d+\.\d+$/.test(tag) ||
        !Array.isArray(release.assets)) {
      throw new Error('Unexpected stable release data');
    }

    const version = tag.replace(/^v/, '');
    const downloadBase = `${releasesUrl}/download/${tag}/`;
    const attached = new Map();
    for (const asset of release.assets) {
      if (typeof asset?.name !== 'string') continue;
      const expectedUrl = downloadBase + encodeURIComponent(asset.name);
      if (asset.browser_download_url === expectedUrl) attached.set(asset.name, expectedUrl);
    }

    for (const { link, filenameSuffix, label, accessibleLabel } of packages.values()) {
      const url = attached.get(`GhostKeys-${version}${filenameSuffix}`);
      if (url) {
        link.href = url;
        link.textContent = label;
        link.setAttribute('aria-label', accessibleLabel);
      } else {
        link.removeAttribute('href');
        link.textContent = 'Unavailable';
        link.removeAttribute('aria-label');
      }
    }

    const checksumUrl = attached.get('SHA256SUMS.txt');
    checksums.hidden = !checksumUrl;
    if (checksumUrl) checksums.href = checksumUrl;
    else checksums.removeAttribute('href');
    releasePage.href = `${releasesUrl}/tag/${tag}`;
    document.querySelectorAll('[data-release-version]').forEach(node => {
      node.textContent = version;
    });
    document.querySelector('#release-label').textContent = 'Latest stable release';
    verifiedVersion = version;
    status.textContent = '';
    updateDownload();
  } catch {
    status.textContent = verifiedVersion
      ? `GitHub could not be reached for an update. Showing the last verified release (${verifiedVersion}).`
      : `GitHub could not be reached for an update. Showing the bundled release (${fallbackVersion}).`;
  } finally {
    clearTimeout(timeout);
  }
}

updateDownload();
picker.addEventListener('change', updateDownload);
window.addEventListener('pageshow', updateDownload);
picker.hidden = false;
alternatives.open = false;
refreshRelease();
setInterval(() => {
  if (!document.hidden) refreshRelease();
}, 5 * 60 * 1000);

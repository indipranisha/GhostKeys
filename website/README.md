# GhostKeys project website

Public URL: https://ghostkeys.prateekdubey.in/

The existing static website design and release-download behavior are preserved. The home page adds the nine-video library, and the original demo is refreshed. Media lives in ../docs/video-library rather than being duplicated in this source folder.

Build a deployable directory with:

```sh
python3 website/build.py --output /absolute/path/to/ghostkeys-site
```

The build copies static website files and the public video library. No application build or credentials are needed. Serve the output root at the existing domain. Preserve HTTPS redirects, cPanel account settings and existing document-root configuration. For deployment, use the existing domain’s document root and keep uploaded package/backup archives outside public web content.

The site should serve MP4 with video/mp4 and byte-range support, VTT with text/vtt, and GIF with image/gif. Verify /, /videos/, all media links, /robots.txt and /sitemap.xml after publishing.

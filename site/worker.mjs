const BASE = '/weekly';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === 'www.woodui.com') {
      url.hostname = 'woodui.com';
      return Response.redirect(url.toString(), 301);
    }
    if (url.pathname === BASE) return Response.redirect(`${url.origin}${BASE}/`, 301);
    if (url.pathname.startsWith(`${BASE}/`)) {
      const stripped = new URL(request.url);
      stripped.pathname = url.pathname.slice(BASE.length) || '/';
      return env.ASSETS.fetch(new Request(stripped, request));
    }
    return env.ASSETS.fetch(request);
  },
};

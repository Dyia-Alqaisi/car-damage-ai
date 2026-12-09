// Mu'ayin on the company domain: muayin.uc-tech.ai -> the Modal app.
// Every request (pages, API, photo uploads, PDFs) is passed through unchanged; visitors only see the subdomain.
const ORIGIN = "https://dyiaalqaisi99--muayin.us-east.modal.run";

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const target = ORIGIN + url.pathname + url.search;
    // new Request(target, request) keeps method, headers and the streamed body; Host becomes the origin's.
    const response = await fetch(new Request(target, request), { redirect: "manual" });
    // If the origin redirects to itself, keep the visitor on our domain.
    const location = response.headers.get("location");
    if (location && location.startsWith(ORIGIN)) {
      const r = new Response(response.body, response);
      r.headers.set("location", location.replace(ORIGIN, url.origin));
      return r;
    }
    return response;
  },
};

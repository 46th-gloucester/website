import links from "./src/_data/links.json" with { type: "json" };

const required = ["Name", "Email", "Event", "Venue"];
const fields = [...required, "Date", "Time", "Details"];
const email = /^[^\s@<>,;:\x00-\x1f]+@[^\s@<>,;:\x00-\x1f]+\.[^\s@<>,;:\x00-\x1f]+$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/band") return new Response(null, { status: 404 });
    if (request.method !== "POST") {
      return new Response(null, { status: 405, headers: { Allow: "POST" } });
    }
    if (request.headers.get("Origin") !== url.origin) return new Response(null, { status: 403 });
    if (request.headers.get("Content-Type") !== "application/json") {
      return new Response(null, { status: 415 });
    }
    const length = Number(request.headers.get("Content-Length"));
    if (!length || length > 16384) return new Response(null, { status: 413 });

    const { success } = await env.ENQUIRIES.limit({ key: request.headers.get("CF-Connecting-IP") });
    if (!success) return new Response(null, { status: 429 });

    const data = await request.json().catch(() => null);
    if (!data || typeof data !== "object") return new Response(null, { status: 400 });

    const lines = [];
    for (const field of fields) {
      const value = data[field] ?? "";
      if (typeof value !== "string" || value.length > (field === "Details" ? 2000 : 254)) {
        return new Response(null, { status: 400 });
      }
      data[field] = value.trim();
      if (data[field]) lines.push(`${field}: ${data[field]}`);
    }
    if (required.some(field => !data[field]) || !email.test(data.Email)) {
      return new Response(null, { status: 400 });
    }
    if (data.Date) {
      const date = new Date(data.Date);
      if (isNaN(date) || date.toISOString().slice(0, 10) !== data.Date) {
        return new Response(null, { status: 400 });
      }
    }

    try {
      await env.EMAIL.send({
        from: "website@mail.46thgloucester.org.uk",
        to: links.bandEmail,
        replyTo: data.Email,
        subject: "Band booking enquiry",
        text: lines.join("\n"),
      });
    } catch (error) {
      console.error("Enquiry delivery failed", error.code ?? error.name);
      return new Response(null, { status: 503 });
    }
    return new Response(null, { status: 204 });
  },
};

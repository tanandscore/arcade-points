import player from "./player.json";
export const dynamic = "force-dynamic";
// Sounding Glass is a free game: anyone may open it, with or without an account.
export async function GET() {
  return new Response(player.html,{headers:{"Cache-Control":"private, no-store","Content-Type":"text/html; charset=utf-8","Content-Security-Policy":"frame-ancestors 'self'"}});
}

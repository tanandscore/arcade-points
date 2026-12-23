import player from "./player.json";
import {createServerSupabase} from "@/lib/supabaseServer";
import {hasSubscriptionAccess} from "@/lib/access";
export const dynamic = "force-dynamic";
export async function GET(request) {
  const supabase = await createServerSupabase();
  const {data:{user}} = await supabase.auth.getUser();
  const headers = {"Cache-Control":"private, no-store","Content-Type":"text/html; charset=utf-8","Content-Security-Policy":"frame-ancestors 'self'"};
  if (!user) return new Response("Sign in to play.",{status:401,headers});
  const {data:profile} = await supabase.from("profiles").select("is_admin, bonus_subscription_until").eq("id",user.id).single();
  if (!profile?.is_admin && !(await hasSubscriptionAccess(supabase,user.id,"premium",profile))) return new Response("Power Pass required.",{status:403,headers});
  return new Response(player.html,{headers});
}

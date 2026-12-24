import { iconResponse } from "@/lib/iconMark";


export async function GET() {
  return iconResponse(512);
}

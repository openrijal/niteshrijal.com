import { postIndex } from "@lib/journalPosts"

// @spec WRITING-003
export async function GET() {
  return Response.json(await postIndex())
}

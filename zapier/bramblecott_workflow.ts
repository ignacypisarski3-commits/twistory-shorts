import { defineDurable } from "@zapier/zapier-durable";
import { createZapierSdk } from "@zapier/zapier-sdk";
import { z } from "zod";

const sdk = createZapierSdk();

// Bramblecott: post the next "ready" Short from the bram_queue tab of the "Twistory queue" sheet to YouTube, then log it in the bram_posted tab.
const SHEETS_APP_KEY = "GoogleSheetsV2CLIAPI";
const SHEETS_CONNECTION = "sheets_main";
const SPREADSHEET_ID = "18jrEmoiStvZ-m8zQ0j9JjrKOCo8LpuJRRqUIreGTAZA";
const QUEUE_WS = "503610657";    // "bram_queue" tab: IMPORTDATA of bramblecott/queue.csv + status formula
const POSTED_WS = "1996245352";  // "bram_posted" tab: log written by this workflow
const YOUTUBE_APP_KEY = "YouTubeV4CLIAPI";
const YOUTUBE_CONNECTION = "youtube_bramblecott";   // must be the Bramblecott channel, NOT the Twistory one

// Optional input, used only for testing: dry_run=true finds the next row but posts nothing.
const InputSchema = z.object({ dry_run: z.boolean().nullable().optional() }).loose();

const workflow = defineDurable({
  name: "bramblecott-post-next-short",
  inputSchema: InputSchema,
  run: async (ctx, rawInput) => {
    const input = InputSchema.parse(rawInput ?? {});

    const found = await ctx.step("find-next-ready-row", async () =>
      sdk.runAction({
        appKey: SHEETS_APP_KEY,
        actionType: "search",
        actionKey: "lookup_row",
        connection: SHEETS_CONNECTION,
        inputs: { spreadsheet: SPREADSHEET_ID, worksheet: QUEUE_WS, lookup_key: "COL$E", lookup_value: "ready" },
      }),
    );

    const row = found.data[0] as Record<string, unknown> | undefined;
    if (!row || row["COL$E"] !== "ready") {
      return { skipped: true, reason: "queue-empty" };
    }
    const rowId = String(row["id"] ?? row["row"]);
    const slug = String(row["COL$A"] ?? "");
    const title = String(row["COL$B"] ?? "").trim();
    const description = String(row["COL$C"] ?? "").split("\\n").join("\n").trim();
    const videoUrl = String(row["COL$D"] ?? "").trim();

    if (input.dry_run) {
      return { dry_run: true, would_post: { rowId, slug, title, videoUrl, description } };
    }

    if (!title || !videoUrl.startsWith("https://")) {
      await ctx.step("log-row-invalid", async () =>
        sdk.runAction({
          appKey: SHEETS_APP_KEY,
          actionType: "write",
          actionKey: "add_row",
          connection: SHEETS_CONNECTION,
          inputs: { spreadsheet: SPREADSHEET_ID, worksheet: POSTED_WS, "COL$A": slug, "COL$B": "failed: missing title or video_url" },
        }),
      );
      return { skipped: true, reason: "invalid-row", rowId };
    }

    const tags = Array.from(new Set((description.match(/#(\w+)/g) ?? []).map((t) => t.slice(1)))).slice(0, 10);

    const upload = await ctx.step("upload-short-to-youtube", async () =>
      sdk.runAction({
        appKey: YOUTUBE_APP_KEY,
        actionType: "write",
        actionKey: "upload_video",
        connection: YOUTUBE_CONNECTION,
        inputs: {
          title,
          description,
          video: videoUrl,
          privacy_status: "public",
          made_for_kids: "false",
          tags,
          default_language: "en",
          default_audio_language: "en",
        },
      }),
    );

    const video = upload.data[0] as Record<string, unknown> | undefined;
    const videoId = String(video?.["id"] ?? "");
    const shortsUrl = videoId ? `https://www.youtube.com/shorts/${videoId}` : "";
    const publishedAt = String(video?.["publishedAt"] ?? "");

    await ctx.step("log-posted-video", async () =>
      sdk.runAction({
        appKey: SHEETS_APP_KEY,
        actionType: "write",
        actionKey: "add_row",
        connection: SHEETS_CONNECTION,
        inputs: {
          spreadsheet: SPREADSHEET_ID,
          worksheet: POSTED_WS,
          "COL$A": slug,
          "COL$B": shortsUrl || "check: upload returned no id",
          "COL$C": publishedAt,
        },
      }),
    );

    return { posted: Boolean(videoId), slug, title, shortsUrl };
  },
});

export default workflow;

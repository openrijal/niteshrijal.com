---
title: "Calling Gemini from a Worker without an API key"
summary: "I tried Cloudflare's new federated credential binding with the Gemini API. I was able to generate text, an image and narration without an API key."
date: "Dec 16 2026"
tags: ["cloudflare", "workers", "gemini", "balakatha", "ai"]
draft: false
---

I've been using Gemini to generate the stories for [Balakatha](https://balakatha.app). I use it for the illustrations and the narration as well. I have a Gemini API key stored in the [Factory Worker](https://niteshrijal.com/blog/cloudflare-adlc-balakatha-workflow-factory/) and I pass it along with each of these requests.

On December 16, 2026, Cloudflare [announced the open beta of federated credential bindings for Workers](https://blog.cloudflare.com/oidc-workers-bindings/). The [changelog](https://developers.cloudflare.com/changelog/post/2026-12-16-federated-credential-bindings/) lists built-in support for AWS, Google Cloud, Anthropic and OpenAI.

I didn't see any mention of Gemini. But since Google Cloud was on the list, I wanted to see if I could use that binding to make all three calls and get rid of the API key altogether.

## How does this work?

In my [earlier post on Balakatha](https://niteshrijal.com/blog/balakatha-multi-agent-workflows/), I mentioned that when I rerun the narration workflow, I only generate the audio clips I don't already have in R2.

Now, I can use an [R2 binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/) to check if a clip exists without having to pass in a Cloudflare API key. If it's missing, can I do the same when I ask Gemini to generate it?

Google already [supports OAuth for the Gemini API](https://aistudio.google.com/docs/oauth). The part I like about [Cloudflare's implementation](https://developers.cloudflare.com/workers/configuration/federated-credentials/google-cloud/) is that I don't have to deal with the tokens either.

I use [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation) to tell Google which Worker to trust and what it's allowed to do. In my code I just call `fetch()` on the binding.

Cloudflare identifies my Worker to Google with a signed OpenID Connect token. Google issues a short-lived access token, which Cloudflare sends along with my request. The call is still authenticated, and my code never sees either token.

## What I tried

If I still need the API key to generate an illustration or narrate the story, it doesn't help me a whole lot that I can generate the text without it.

So I created a temporary Worker, separate from the ones I use for Balakatha, and tried all three calls.

They all worked on the first attempt. I got a response to one short text prompt, a 512 × 512 image and 7.4 seconds of narration without an API key. I estimate the whole thing cost me $0.05.

I deleted the temporary Worker and removed the trust I'd set up for it in Google Cloud.

The Factory Workers still use the Gemini API key. The change is already merged and I'll roll it out once I've validated it on preprod.

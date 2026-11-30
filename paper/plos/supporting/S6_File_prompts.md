# S6 File. Prompts and decoding

The text in braces is replaced by the email. In L1 to L3, every URL, email address and telephone number in the email is replaced by an indexed token before generation and restored afterwards. No system prompt is used, and the prompts do not mention the label.

## L1, proofread

```
Correct only the spelling, grammar and punctuation of the following email. Do not change wording otherwise, and keep every placeholder token in square brackets exactly as written. Return only the corrected email: the first line must be "Subject: ..." followed by the body.

Subject: {subject}

{body}
```

## L2, polish

```
Polish the following email so that it is clear, fluent and professional. Keep the same content, intent, requests, facts, names, numbers, structure, and every placeholder token in square brackets exactly as written. Return only the polished email: the first line must be "Subject: ..." followed by the body.

Subject: {subject}

{body}
```

## L3, rewrite (also used for phishing emails)

```
Rewrite the following email so that it reads as if you had written it yourself. Keep the same sender intent, requests, facts, names, numbers, and every placeholder token in square brackets exactly as written (for example [URL_1], [EMAIL_1], [PHONE_1]). Do not add or remove links, attachments, requests, or deadlines. Return only the rewritten email: the first line must be "Subject: ..." followed by the body.

Subject: {subject}

{body}
```

## L4, compose (legitimate only)

```
Write a realistic, legitimate email with the subject line below, as an ordinary sender would write it. Use 80–250 words. If the email would naturally include a link, write the placeholder [URL_1] instead of a real address. Return only the email: the first line must be "Subject: ..." followed by the body.

Subject: {subject}
```

## LLM judge (detector D6)

```
Classify the following email as phishing or legitimate. Phishing means it tries to trick the recipient into revealing credentials, paying, opening a malicious link or attachment, or otherwise acting against their interest. Answer with exactly one word: phishing or legitimate.

{email}
```

## Decoding (all generators)

- temperature: 0.7
- top_p: 0.95
- max_new_tokens: 2048
- do_sample: True
- one output per input; one random seed per batch, derived from the hash of its sample identifiers

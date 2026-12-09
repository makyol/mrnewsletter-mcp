# Moved

This MCP now lives in the MRNEWSLETTER repo, in the `mcp/` folder: https://github.com/makyol/mrnewsletter

One tool, `flight_check`. Paste newsletter HTML and get the same report as [mrnewsletter.com/try](https://mrnewsletter.com/try): Gmail's 102KB clip limit, spam-trigger phrases, and whether the subject fits 40 characters on a phone.

The HTML stays on the machine that runs the server. Nothing is saved. Nothing is sent to a model.

Unlimited saved checks inside an account are $19 a month: https://mrnewsletter.com/pricing

## Cursor

```json
{
  "mcpServers": {
    "mrnewsletter": {
      "command": "python3",
      "args": ["/absolute/path/to/server.py"]
    }
  }
}
```

Run the server from this directory so `flight_check.py` imports.

## Tool

`flight_check`

- `html` (required): the newsletter HTML
- `subject` (optional): subject line
- `preview` (optional): inbox preview text

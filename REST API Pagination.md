
Page number:
``` http
GET /api/v1/devices?page=3&pageSize=50
```

 Offset and limit - `offset` is the number of items to skip
 ``` http
 GET /api/v1/sessions?offset=0&limit=50
 ```
Maps neatly to SQL:
``` sql
SELECT ...
LIMIT 50 OFFSET 50;
```

Cursor-based:
* Remembers a specific "cursor" item by ID
* If items are added or removed, pages do not slip
* Can be a date too
```
GET /messages?beforeId=6%max=3

GET /messages?afterDate=2026-11-22T15:30:00.773Z&max=2
```
Response contains next cursor item:
``` json
{
  "results": [...],
  "nextCursor": "abc123xyz"
}
```

**Example**: Webex pagination implements **Web Linking** by returning the `Link` header (only when there are more pages) that contains the URL for the next request. The URL includes `after`  - the ID of the cursor element. The `rel` can be `next` or `first` or `prev`.

``` http
Link: <https://webexapis.com/v1/people?displayName=Harold&max=10&before&after=Y2lzY29zcGFyazovL3VzL1BFT1BMRS83MTZlOWQxYy1jYTQ0LTRmZWQtOGZjYS05ZGY0YjRmNDE3ZjU>; rel="next"
```

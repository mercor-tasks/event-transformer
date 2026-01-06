This application is responsible for transforming an incoming event to another event. All the incoming and outgoing events in the transform event API are json.

The events are transformed based on rules. Each rule contains a transforming logic in a json format. It consists of following attributes.

- mode: can be KEEP_ALL, KEEP_ONLY. `KEEP_ALL` means all attributes which are not transformed will be kept as is. `KEEP_ONLY` only keeps the transformed attributes, and drops everything else.
- transforms: This is a list of jsons with some set of keys each having a meaning. Following is a sample rule json.

```json
{
  "mode": "KEEP_ALL",
  "transforms": [
    {
      "original_key": "name",
      "updated_key": "Name",
      "action": "UPPERCASE"
    },
    {
      "original_key": "username",
      "updated_key": "username",
      "action": "LOWERCASE"
    },
    {
      "original_key": "email",
      "updated_key": "email",
      "action": "LOWERCASE"
    },
    {
      "updated_key": "bio",
      "action": "SET_VALUE",
      "value": "Perfect day!"
    }
  ]
}
```

Here's how it works.

- The mode is KEEP_ALL, this means any attribute which are not transformed will be kept as is in the resulting payload.
- The transforms contains a list of 4 jsons.
  1. The first transform converts the key `name` from original json to `Name`, and makes it's value uppercase.
  2. The second transform keeps the key same `username`, but lowercases it's value.
  3. The 3rd transform keeps the key same `email`, but lowercases it's value.
  4. The 4th transform introduces a new key `bio` if it's not present in the original payload, and sets it's value to `Perfect day!` regardless any existing value is present or not.

##### Supports

- Only actions supported by the transformer service are UPPERCASE/LOWERCASE/SET_VALUE.
- The original incoming json can be nested but it will have it's limitations. If a root key which has nested json or list as value is tried for lowercase/uppercase action, it should throw a 400. However, root key with nested json can be set with a value (i.e. SET_VALUE action is performable)
- All the keys tried for UPPERCASE/LOWERCASE action must have string values, and a 400 will be thrown otherwise.
- For UPPERCASE/LOWERCASE action, if the original key is not present in the root of the element, raise a bad request.
- The service should always execute the transforms sequentially, using following strategy.
  1. If key `a` is transformed to key `b`, and `b` to `c` (assuming both a and b exists in the original json), updated json will follow each transform one by one referring to original json. i.e. updated.b = original.a, updated.c = original.b
  2. If a transform does key a -> key b, and key b already exists in the original json, the transform will override it in the transformed json with the value of key "a" of original json with provided action in the transform.

##### Transform event API contract

Request Method: POST
Endpoint: /transform
Requst Body:

```json
{
  "ruleId": 1,
  "payload": "{\"name\": \"John Doe\", \"username\": \"johnDoughnut\", \"email\": \"doughnut.john@HELLO.com\"}"
}
```

The rule should be picked up from the DB based on ruleId (404 if rule is not found), and transform the payload based on the rule transforms according to above logic.
If incoming `payload` attribute is not a valid stringified json, raise a bad request.

Response Body:
In the response body transformedPayload should be a stringified json of the transformation of original json.

```json
{
  "transformedPayload": "..."
}
```

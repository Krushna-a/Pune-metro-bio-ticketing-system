# MongoDB Schema Documentation

## Database: metro_ticketing

### Collection: tickets

```json
{
  "ticket_id": "string (UUID)",
  "passenger_id": "string",
  "source_station": "string",
  "destination_station": "string",
  "fare": "float",
  "encrypted_face_encoding": "string (encrypted)",
  "journey_status": "string (Active/Completed)",
  "created_at": "datetime",
  "completed_at": "datetime (optional)"
}
```

### Field Descriptions

- **ticket_id**: Unique identifier for the ticket (UUID format)
- **passenger_id**: Identifier for the passenger
- **source_station**: Starting metro station
- **destination_station**: Ending metro station
- **fare**: Ticket price
- **encrypted_face_encoding**: AES encrypted face encoding (deleted after journey completion)
- **journey_status**: Current status - "Active" or "Completed"
- **created_at**: Timestamp when ticket was created
- **completed_at**: Timestamp when journey was completed (only for completed tickets)

### Indexes

```javascript
db.tickets.createIndex({ "ticket_id": 1 }, { unique: true })
db.tickets.createIndex({ "journey_status": 1 })
db.tickets.createIndex({ "passenger_id": 1 })
```

### Privacy Notes

- Face encodings are encrypted using Fernet (AES-128)
- Raw face images are never stored
- Biometric data (encrypted_face_encoding) is automatically deleted when journey_status changes to "Completed"
- Only face encodings are stored, not actual images

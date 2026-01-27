# Database Configuration for Deployment

## Setting up Neon PostgreSQL for Production

When deploying your backend to Hugging Face Spaces, you need to configure your database connection to use Neon PostgreSQL instead of the local SQLite database.

### Steps to Configure:

1. **Create a Neon Database:**
   - Go to [neon.tech](https://neon.tech) and create an account
   - Create a new project and database
   - Note down your connection string

2. **Update Environment Variables in Hugging Face Spaces:**
   - In your Hugging Face Space settings, add/update the environment variable:
     ```
     DATABASE_URL=postgresql://username:password@ep-your-project-name.region.aws.neon.tech/your-database-name?sslmode=require
     ```

3. **Connection String Format:**
   ```
   postgresql://[username]:[password]@[host]:[port]/[database]?sslmode=require
   ```

### Important Notes:
- The `DATABASE_URL` in your local `.env` file uses SQLite for development: `sqlite:///./todo_app.db`
- The deployed version will use the environment variable to connect to Neon PostgreSQL
- Your backend code already supports both SQLite and PostgreSQL databases
- The `sslmode=require` parameter is important for secure connections to Neon

### Troubleshooting:
- If you see "relation does not exist" errors, make sure your database tables are created
- Check that your Neon database connection string is correctly formatted
- Verify that your Hugging Face Space has internet access to connect to Neon
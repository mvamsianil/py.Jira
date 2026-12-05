
import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

const metrics = [
  { title: "Total Projects", value: "0", description: "Active projects" },
  { title: "Total Issues", value: "0", description: "Across all projects" },
  { title: "In Progress", value: "0", description: "Currently being worked on" },
  { title: "Completed", value: "0", description: "Issues completed" },
];

export default function Dashboard() {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>

      <Typography color="text.secondary" sx={{ mb: 4 }}>
        Welcome to your py.Jira workspace.
      </Typography>

      <Grid container spacing={3}>
        {metrics.map((metric) => (
          <Grid item xs={12} sm={6} lg={3} key={metric.title}>
            <Card elevation={0} sx={{ border: "1px solid #E2E8F0" }}>
              <CardContent>
                <Typography color="text.secondary" variant="body2">
                  {metric.title}
                </Typography>

                <Typography variant="h4" sx={{ my: 1 }}>
                  {metric.value}
                </Typography>

                <Typography variant="caption" color="text.secondary">
                  {metric.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
}

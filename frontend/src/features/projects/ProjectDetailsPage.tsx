
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Stack,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import BugReportOutlinedIcon from "@mui/icons-material/BugReportOutlined";

import { projectsApi, type Project } from "../../api/projects";
import { issuesApi, type Issue } from "../../api/issues";
import {
  referenceDataApi,
  type ReferenceItem,
} from "../../api/referenceData";

export default function ProjectDetailsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();

  const [project, setProject] = useState<Project | null>(null);
  const [issues, setIssues] = useState<Issue[]>([]);
  const [issueTypes, setIssueTypes] = useState<ReferenceItem[]>([]);
  const [statuses, setStatuses] = useState<ReferenceItem[]>([]);
  const [priorities, setPriorities] = useState<ReferenceItem[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadData = async () => {
      if (!projectId) return;

      try {
        setLoading(true);
        setError("");

        const [
          projectData,
          issueData,
          types,
          statusData,
          priorityData,
        ] = await Promise.all([
          projectsApi.getProject(projectId),
          issuesApi.getProjectIssues(projectId),
          referenceDataApi.getIssueTypes(),
          referenceDataApi.getStatuses(),
          referenceDataApi.getPriorities(),
        ]);

        setProject(projectData);
        setIssues(issueData.items);
        setIssueTypes(types);
        setStatuses(statusData);
        setPriorities(priorityData);
      } catch {
        setError("Unable to load project details or reference data.");
      } finally {
        setLoading(false);
      }
    };

    void loadData();
  }, [projectId]);

  const getName = (
    items: ReferenceItem[],
    id: string
  ): string => {
    return items.find((item) => item.id === id)?.name ?? "Unknown";
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" py={8}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !project) {
    return (
      <Alert severity="error">
        {error || "Project not found."}
      </Alert>
    );
  }

  return (
    <Box>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate("/projects")}
        sx={{ mb: 2 }}
      >
        Back to Projects
      </Button>

      <Stack
        direction={{ xs: "column", sm: "row" }}
        justifyContent="space-between"
        alignItems={{ xs: "flex-start", sm: "center" }}
        mb={3}
        spacing={2}
      >
        <Box>
          <Typography variant="h4" fontWeight={700}>
            {project.name}
          </Typography>
          <Typography color="text.secondary">
            {project.project_key} · Project Workspace
          </Typography>
        </Box>

        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() =>
            navigate(`/projects/${project.id}/issues/new`)
          }
        >
          Create Issue
        </Button>
      </Stack>

      <Card variant="outlined" sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="subtitle2" color="text.secondary">
            About this project
          </Typography>
          <Typography mt={1}>
            {project.description || "No description provided."}
          </Typography>
        </CardContent>
      </Card>

      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
        mb={2}
      >
        <Typography variant="h5" fontWeight={700}>
          Issues
        </Typography>
        <Chip label={`${issues.length} issues`} variant="outlined" />
      </Stack>

      {issues.length === 0 ? (
        <Card variant="outlined">
          <CardContent sx={{ textAlign: "center", py: 6 }}>
            <BugReportOutlinedIcon
              sx={{ fontSize: 48, color: "text.secondary" }}
            />
            <Typography variant="h6" mt={1}>
              No issues yet
            </Typography>
            <Typography color="text.secondary" mb={2}>
              Create your first issue to start tracking work.
            </Typography>
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() =>
                navigate(`/projects/${project.id}/issues/new`)
              }
            >
              Create Issue
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Stack spacing={1.5}>
          {issues.map((issue) => (
            <Card key={issue.id} variant="outlined">
              <CardContent>
                <Stack
                  direction={{ xs: "column", sm: "row" }}
                  justifyContent="space-between"
                  spacing={2}
                >
                  <Box>
                    <Typography
                      variant="caption"
                      color="primary"
                      fontWeight={700}
                    >
                      {issue.issue_key}
                    </Typography>

                    <Typography fontWeight={600}>
                      {issue.title}
                    </Typography>

                    {issue.description && (
                      <Typography
                        variant="body2"
                        color="text.secondary"
                        mt={0.5}
                      >
                        {issue.description}
                      </Typography>
                    )}
                  </Box>

                  <Stack
                    direction="row"
                    spacing={1}
                    alignItems="center"
                    flexWrap="wrap"
                    useFlexGap
                  >
                    <Chip
                      label={getName(issueTypes, issue.issue_type_id)}
                      size="small"
                    />
                    <Chip
                      label={getName(statuses, issue.status_id)}
                      size="small"
                      color="info"
                    />
                    <Chip
                      label={getName(priorities, issue.priority_id)}
                      size="small"
                      color="warning"
                    />
                  </Stack>
                </Stack>
              </CardContent>
            </Card>
          ))}
        </Stack>
      )}
    </Box>
  );
}

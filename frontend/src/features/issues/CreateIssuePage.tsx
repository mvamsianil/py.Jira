import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  MenuItem,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";

import { issuesApi } from "../../api/issues";
import { projectsApi, type Project } from "../../api/projects";
import {
  referenceDataApi,
  type ReferenceItem,
} from "../../api/referenceData";

export default function CreateIssuePage() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();

  const [project, setProject] = useState<Project | null>(null);
  const [issueTypes, setIssueTypes] = useState<ReferenceItem[]>([]);
  const [priorities, setPriorities] = useState<ReferenceItem[]>([]);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [issueTypeId, setIssueTypeId] = useState("");
  const [priorityId, setPriorityId] = useState("");
  const [dueDate, setDueDate] = useState("");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadFormData = async () => {
      if (!projectId) return;

      try {
        setLoading(true);
        setError("");

        const [projectData, types, priorityData] = await Promise.all([
          projectsApi.getProject(projectId),
          referenceDataApi.getIssueTypes(),
          referenceDataApi.getPriorities(),
        ]);

        setProject(projectData);
        setIssueTypes(types);
        setPriorities(priorityData);

        if (types.length > 0) setIssueTypeId(String(types[0].id));
        if (priorityData.length > 0) {
          setPriorityId(String(priorityData[0].id));
        }
      } catch {
        setError("Unable to load the issue creation form.");
      } finally {
        setLoading(false);
      }
    };

    void loadFormData();
  }, [projectId]);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!projectId || !title.trim() || !issueTypeId || !priorityId) {
      setError("Please complete all required fields.");
      return;
    }

    try {
      setSaving(true);
      setError("");

      const issue = await issuesApi.createIssue(projectId, {
        title: title.trim(),
        description: description.trim() || undefined,
        issue_type_id: issueTypeId,
        priority_id: priorityId,
        due_date: dueDate || undefined,
      });

      navigate(`/projects/${projectId}`, {
        state: { createdIssueKey: issue.issue_key },
      });
    } catch {
      setError("Unable to create issue. Please check the details and try again.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" py={8}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box maxWidth={800}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate(`/projects/${projectId}`)}
        sx={{ mb: 2 }}
      >
        Back to Project
      </Button>

      <Typography variant="h4" fontWeight={700} mb={1}>
        Create Issue
      </Typography>

      <Typography color="text.secondary" mb={3}>
        {project?.name} · {project?.project_key}
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Paper variant="outlined" sx={{ p: 3 }}>
        <Box component="form" onSubmit={handleSubmit}>
          <Stack spacing={3}>
            <TextField
              label="Issue Title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              required
              fullWidth
              inputProps={{ maxLength: 255 }}
            />

            <TextField
              label="Description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              multiline
              rows={5}
              fullWidth
            />

            <TextField
              select
              label="Issue Type"
              value={issueTypeId}
              onChange={(event) => setIssueTypeId(event.target.value)}
              required
              fullWidth
            >
              {issueTypes.map((type) => (
                <MenuItem key={type.id} value={String(type.id)}>
                  {type.name}
                </MenuItem>
              ))}
            </TextField>

            <TextField
              select
              label="Priority"
              value={priorityId}
              onChange={(event) => setPriorityId(event.target.value)}
              required
              fullWidth
            >
              {priorities.map((priority) => (
                <MenuItem key={priority.id} value={String(priority.id)}>
                  {priority.name}
                </MenuItem>
              ))}
            </TextField>

            <TextField
              label="Due Date"
              type="date"
              value={dueDate}
              onChange={(event) => setDueDate(event.target.value)}
              fullWidth
              slotProps={{ inputLabel: { shrink: true } }}
            />

            <Stack direction="row" justifyContent="flex-end" spacing={2}>
              <Button
                onClick={() => navigate(`/projects/${projectId}`)}
                disabled={saving}
              >
                Cancel
              </Button>

              <Button
                type="submit"
                variant="contained"
                disabled={
                  saving ||
                  !title.trim() ||
                  !issueTypeId ||
                  !priorityId
                }
              >
                {saving ? "Creating..." : "Create Issue"}
              </Button>
            </Stack>
          </Stack>
        </Box>
      </Paper>
    </Box>
  );
}
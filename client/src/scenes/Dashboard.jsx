import React, { useMemo } from "react";
import { useGetAuthenticatedUserQuery } from "@/state/api";
import { useNavigate } from "react-router-dom";
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  LinearProgress,
  useTheme,
} from "@mui/material";
import Header from "@/components/Header";

const Dashboard = () => {
  const navigate = useNavigate();
  const theme = useTheme();
  const { data, isLoading, isError } = useGetAuthenticatedUserQuery();
  const user = data?.user;

  const progress = useMemo(() => {
    if (!user?.tasks?.length) return 0;
    const completed = user.tasks.filter(task => task.completed).length;
    return Math.round((completed / user.tasks.length) * 100);
  }, [user]);

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height="100vh">
        <Typography variant="h6" color="text.secondary" sx={{ animation: "pulse 2s infinite" }}>
          Loading...
        </Typography>
      </Box>
    );
  }

  if (isError || !user) {
    return (
      <Box textAlign="center" mt={10}>
        <Typography variant="h6" color="error">
          Failed to load user data. Please log in again.
        </Typography>
      </Box>
    );
  }

  return (
    <Box m="1.5rem 2.5rem">
      <Header title="DASHBOARD" subtitle={`Welcome, ${user.name}`} />

      <Grid container spacing={3} mt={1}>
        {/* User + Progress Card */}
        <Grid item xs={12} md={6}>
          <Card
            sx={{
              backgroundColor: theme.palette.background.alt,
              borderRadius: "0.55rem",
              color: theme.palette.text.primary,
              height: "100%",
            }}
          >
            <CardContent>
              <Typography variant="h4" color={theme.palette.secondary[400]} gutterBottom>
                Hello, {user.username}
              </Typography>
              <Typography variant="subtitle1" fontWeight="bold" sx={{ mb: 1 }}>
                Task Completion: {progress}%
              </Typography>
              <LinearProgress
                variant="determinate"
                value={progress}
                sx={{
                  height: 10,
                  borderRadius: 5,
                  backgroundColor: theme.palette.background.paper,
                  "& .MuiLinearProgress-bar": {
                    backgroundColor: theme.palette.secondary.main,
                  },
                }}
              />
              <Typography mt={3} variant="subtitle1" fontWeight="bold">
                Total Tasks: {user.tasks?.length || 0}
              </Typography>
              <Typography variant="body2">
                Completed: {user.tasks?.filter(t => t.completed).length || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Analytics Placeholder */}
        <Grid item xs={12} md={6}>
          <Card
            sx={{
              backgroundColor: theme.palette.background.alt,
              borderRadius: "0.55rem",
              height: "100%",
            }}
          >
            <CardContent>
              <Typography variant="h6" gutterBottom color={theme.palette.secondary[300]}>
                Analytics Placeholder
              </Typography>
              <Typography variant="body2" color={theme.palette.neutral[300]}>
                Add charts, summaries, quick stats, or navigation links here.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;

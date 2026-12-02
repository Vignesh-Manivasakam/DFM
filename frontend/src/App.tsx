import React from 'react';
import { Container, Stack, Title, Text, Loader } from '@mantine/core';
import { useHealth } from './api/useHealth';
import { APP_TITLE, STATUS_CHECKING, STATUS_OK, STATUS_UNAVAILABLE } from './features/home/strings';

export function App(): React.ReactElement {
  const { data, isLoading, isError } = useHealth();

  let statusText = STATUS_CHECKING;
  if (!isLoading) {
    if (isError || !data || data.status !== 'ok') {
      statusText = STATUS_UNAVAILABLE;
    } else {
      statusText = STATUS_OK;
    }
  }

  return (
    <Container size="sm" py="xl">
      <Stack align="center" gap="md">
        <Title order={1}>{APP_TITLE}</Title>
        <Text size="lg" data-testid="api-health-status">
          {statusText}
        </Text>
        {isLoading && <Loader size="sm" />}
      </Stack>
    </Container>
  );
}

export default App;

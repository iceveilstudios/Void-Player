#include "void_engine.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define STB_VORBIS_HEADER_ONLY
#include "extras/stb_vorbis.c"

#define MINIAUDIO_IMPLEMENTATION
#include "miniaudio.h"

#undef STB_VORBIS_HEADER_ONLY
#include "extras/stb_vorbis.c"

struct ve_context {
    ma_engine engine;
    ma_sound sound;
    ma_bool32 engine_ready;
    ma_bool32 sound_ready;
    ma_bool32 paused;
    float volume;
    char last_error[256];
};

static void ve_set_error(ve_context* context, const char* message, ma_result result)
{
    if (!context) {
        return;
    }

    if (result == MA_SUCCESS) {
        context->last_error[0] = '\0';
        return;
    }

    if (message) {
        snprintf(context->last_error, sizeof(context->last_error),
                 "%s (miniaudio: %d)", message, (int)result);
    } else {
        snprintf(context->last_error, sizeof(context->last_error),
                 "Falha no motor de áudio (miniaudio: %d).", (int)result);
    }
}

ve_context* ve_create(void)
{
    ve_context* context = (ve_context*)calloc(1, sizeof(ve_context));
    if (!context) {
        return NULL;
    }

    context->volume = 1.0f;

    ma_result result = ma_engine_init(NULL, &context->engine);
    if (result != MA_SUCCESS) {
        free(context);
        return NULL;
    }

    context->engine_ready = MA_TRUE;
    return context;
}

void ve_destroy(ve_context* context)
{
    if (!context) {
        return;
    }

    if (context->sound_ready) {
        ma_sound_uninit(&context->sound);
        context->sound_ready = MA_FALSE;
    }

    if (context->engine_ready) {
        ma_engine_uninit(&context->engine);
        context->engine_ready = MA_FALSE;
    }

    free(context);
}

int ve_load(ve_context* context, const char* utf8_path)
{
    if (!context || !context->engine_ready || !utf8_path || !utf8_path[0]) {
        return 0;
    }

    if (context->sound_ready) {
        ma_sound_uninit(&context->sound);
        context->sound_ready = MA_FALSE;
    }

    context->paused = MA_FALSE;

    ma_result result = ma_sound_init_from_file(
        &context->engine,
        utf8_path,
        MA_SOUND_FLAG_NO_SPATIALIZATION,
        NULL,
        NULL,
        &context->sound
    );

    if (result != MA_SUCCESS) {
        ve_set_error(context, "Não foi possível decodificar este arquivo", result);
        return 0;
    }

    context->sound_ready = MA_TRUE;
    ma_sound_set_volume(&context->sound, context->volume);
    ve_set_error(context, NULL, MA_SUCCESS);
    return 1;
}

int ve_play(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return 0;
    }

    if (ma_sound_at_end(&context->sound)) {
        ma_sound_seek_to_pcm_frame(&context->sound, 0);
    }

    ma_result result = ma_sound_start(&context->sound);
    if (result != MA_SUCCESS) {
        ve_set_error(context, "Não foi possível iniciar a reprodução", result);
        return 0;
    }

    context->paused = MA_FALSE;
    return 1;
}

void ve_pause(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return;
    }

    if (ma_sound_is_playing(&context->sound)) {
        ma_sound_stop(&context->sound);
        context->paused = MA_TRUE;
    }
}

void ve_stop(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return;
    }

    ma_sound_stop(&context->sound);
    ma_sound_seek_to_pcm_frame(&context->sound, 0);
    context->paused = MA_FALSE;
}

void ve_set_position_ms(ve_context* context, uint64_t position_ms)
{
    if (!context || !context->sound_ready) {
        return;
    }

    float duration = 0.0f;
    if (ma_sound_get_length_in_seconds(&context->sound, &duration) == MA_SUCCESS) {
        const uint64_t max_position = (uint64_t)(duration * 1000.0f);
        if (position_ms > max_position) {
            position_ms = max_position;
        }
    }

    const double target_seconds = (double)position_ms / 1000.0;
    ma_format format;
    ma_uint32 channels = 0;
    ma_uint32 sample_rate = 0;
    ma_channel channel_map[MA_MAX_CHANNELS];
    if (ma_sound_get_data_format(
            &context->sound,
            &format,
            &channels,
            &sample_rate,
            channel_map,
            MA_MAX_CHANNELS) != MA_SUCCESS ||
        sample_rate == 0) {
        return;
    }

    const ma_uint64 target_frames = (ma_uint64)(target_seconds * (double)sample_rate);

    ma_sound_seek_to_pcm_frame(&context->sound, target_frames);
}

uint64_t ve_get_position_ms(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return 0;
    }

    float seconds = 0.0f;
    if (ma_sound_get_cursor_in_seconds(&context->sound, &seconds) != MA_SUCCESS ||
        seconds <= 0.0f) {
        return 0;
    }

    return (uint64_t)(seconds * 1000.0f);
}

uint64_t ve_get_duration_ms(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return 0;
    }

    float seconds = 0.0f;
    if (ma_sound_get_length_in_seconds(&context->sound, &seconds) != MA_SUCCESS ||
        seconds <= 0.0f) {
        return 0;
    }

    return (uint64_t)(seconds * 1000.0f);
}

void ve_set_volume(ve_context* context, float volume)
{
    if (!context) {
        return;
    }

    if (volume < 0.0f) volume = 0.0f;
    if (volume > 1.0f) volume = 1.0f;

    context->volume = volume;
    if (context->sound_ready) {
        ma_sound_set_volume(&context->sound, volume);
    }
}

int ve_get_state(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return 0;
    }

    if (ma_sound_is_playing(&context->sound)) {
        return 1;
    }

    return context->paused ? 2 : 0;
}

int ve_is_at_end(ve_context* context)
{
    if (!context || !context->sound_ready) {
        return 0;
    }

    return ma_sound_at_end(&context->sound) ? 1 : 0;
}

const char* ve_get_last_error(ve_context* context)
{
    if (!context) {
        return "Motor de áudio indisponível.";
    }

    return context->last_error;
}
